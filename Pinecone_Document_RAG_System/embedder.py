"""
Local 384-Dim Semantic Embedder (sentence-transformers/all-MiniLM-L6-v2 via ONNX Runtime).
Uses Attention-Mask-Weighted Mean Pooling + L2 Unit-Sphere Normalization so Cosine Similarity
matches Pinecone's metric='cosine' index exactly.
"""

import os
from pathlib import Path
from typing import List

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer


class MiniLMEmbedder:
    """Offline 384-D Sentence-BERT embedder loaded from cached ONNX Runtime weights."""

    def __init__(self, max_seq_length: int = 256):
        self.max_seq_length = max_seq_length
        cache_dir = Path.home() / ".cache" / "huggingface" / "all-MiniLM-L6-v2"
        tok_path = cache_dir / "tokenizer.json"

        onnx_path = None
        for fname in ["onnx_model_quint8_avx2.onnx", "onnx_model.onnx"]:
            candidate = cache_dir / fname
            if candidate.exists():
                onnx_path = candidate
                break

        if not tok_path.exists() or onnx_path is None:
            raise FileNotFoundError(
                f"Cached all-MiniLM-L6-v2 ONNX files not found in {cache_dir}."
            )

        self.tokenizer = Tokenizer.from_file(str(tok_path))
        self.tokenizer.enable_truncation(max_length=self.max_seq_length)
        self.tokenizer.enable_padding(pad_id=0, pad_token="[PAD]")

        opts = ort.SessionOptions()
        opts.intra_op_num_threads = max(1, os.cpu_count() or 4)
        self.session = ort.InferenceSession(
            str(onnx_path), sess_options=opts, providers=["CPUExecutionProvider"]
        )
        self.input_names = [i.name for i in self.session.get_inputs()]

    def encode(self, texts: List[str]) -> np.ndarray:
        """Encode a list of texts into L2-normalized (N, 384) float32 semantic vectors."""
        encodings = self.tokenizer.encode_batch(texts)
        input_ids = np.array([e.ids for e in encodings], dtype=np.int64)
        attention_mask = np.array([e.attention_mask for e in encodings], dtype=np.int64)
        token_type_ids = np.zeros_like(input_ids, dtype=np.int64)

        feed = {"input_ids": input_ids, "attention_mask": attention_mask}
        if "token_type_ids" in self.input_names:
            feed["token_type_ids"] = token_type_ids

        # Output shape: (batch_size, seq_len, 384)
        token_embeddings = self.session.run(None, feed)[0]

        # Attention-Mask-Weighted Mean Pooling (ignore [PAD] tokens)
        mask_expanded = attention_mask[:, :, None].astype(np.float32)
        sum_embeddings = np.sum(token_embeddings * mask_expanded, axis=1)
        token_counts = np.clip(mask_expanded.sum(axis=1), a_min=1e-9, a_max=None)
        mean_pooled = sum_embeddings / token_counts

        # L2 Unit-Sphere Normalization
        norms = np.clip(np.linalg.norm(mean_pooled, axis=1, keepdims=True), a_min=1e-9, a_max=None)
        return (mean_pooled / norms).astype(np.float32)

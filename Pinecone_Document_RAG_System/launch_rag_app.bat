@echo off
title README RAG Chat Assistant (Pinecone + Gemini)
echo ============================================================
echo   Starting README RAG Chat UI...
echo   Vector DB: Pinecone (news-readme-rag, 43 chunks, 384-D)
echo   URL:       http://127.0.0.1:5050
echo ============================================================
echo.
C:\Users\DELL\anaconda3\python.exe "%~dp0rag_web_app.py"
pause

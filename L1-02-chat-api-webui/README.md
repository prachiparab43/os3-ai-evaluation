# Chat API & Web-Based Chat Interface

A full-stack AI chat application built using FastAPI, React.js, and Google Gemini.

## Features

- FastAPI REST API
- React.js chat interface
- Google Gemini LLM integration
- Session-based conversations
- Persistent session ID using localStorage
- Markdown-formatted AI responses
- Loading/typing indicator
- Error handling
- CORS configuration
- Environment-based API configuration
- Automatic API documentation with Swagger
- Responsive chat UI

## Architecture

```text
React Frontend
      |
      | HTTP / JSON
      v
FastAPI Backend
      |
      v
Session Store
      |
      v
Google Gemini API
#!/usr/bin/env python3
"""
Gmail Service — OAuth Desktop Flow (read/modify)
------------------------------------------------
Creates an authenticated googleapiclient Gmail service using OAuth user flow.
- Stores refresh token in TOKEN_PICKLE (env) or default "token.pickle".
- Scopes default to gmail.modify (safe superset of read-only).

Env vars:
  GMAIL_CREDENTIALS_JSON=/path/credentials.json  (downloaded from Google Cloud)
  GMAIL_TOKEN_PICKLE=/path/token.pickle         (optional)
  GMAIL_SCOPES=readonly|modify                  (optional, default: modify)
"""
from __future__ import annotations

import os
import pickle
from typing import Optional, List, Dict, Any

from googleapiclient.discovery import build  # type: ignore
from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore
from google.auth.transport.requests import Request  # type: ignore

SCOPES_MAP = {
    "readonly": ["https://www.googleapis.com/auth/gmail.readonly"],
    "modify": ["https://www.googleapis.com/auth/gmail.modify"],
}


class GmailService:
    """Serviço para interagir com a API do Gmail."""
    
    def __init__(
        self,
        credentials_path: Optional[str] = None,
        token_pickle_path: Optional[str] = None,
        scopes_key: str = "modify"
    ):
        self.credentials_path = credentials_path or os.environ.get("GMAIL_CREDENTIALS_JSON")
        self.token_pickle_path = token_pickle_path or os.environ.get("GMAIL_TOKEN_PICKLE", "token.pickle")
        self.scopes_key = scopes_key
        self.service = None
        
    def _build_service(self):
        """Constrói o serviço do Gmail."""
        if not self.credentials_path or not os.path.exists(self.credentials_path):
            raise RuntimeError("GMAIL_CREDENTIALS_JSON inválido ou não encontrado.")

        scopes: List[str] = SCOPES_MAP.get(self.scopes_key, SCOPES_MAP["modify"])

        creds = None
        if os.path.exists(self.token_pickle_path):
            with open(self.token_pickle_path, "rb") as f:
                creds = pickle.load(f)

        if not creds or not hasattr(creds, "valid") or not creds.valid:
            if creds and hasattr(creds, "expired") and creds.expired and getattr(creds, "refresh_token", None):
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, scopes)
                creds = flow.run_local_server(port=0)
            with open(self.token_pickle_path, "wb") as f:
                pickle.dump(creds, f)

        self.service = build("gmail", "v1", credentials=creds)
        return self.service
    
    def get_service(self):
        """Retorna o serviço do Gmail, construindo se necessário."""
        if self.service is None:
            self._build_service()
        return self.service
    
    def search_messages(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Busca mensagens no Gmail."""
        service = self.get_service()
        try:
            results = service.users().messages().list(
                userId='me', 
                q=query, 
                maxResults=max_results
            ).execute()
            return results.get('messages', [])
        except Exception as e:
            raise RuntimeError(f"Erro ao buscar mensagens: {e}")
    
    def get_message(self, message_id: str) -> Dict[str, Any]:
        """Obtém uma mensagem específica do Gmail."""
        service = self.get_service()
        try:
            return service.users().messages().get(
                userId='me', 
                id=message_id
            ).execute()
        except Exception as e:
            raise RuntimeError(f"Erro ao obter mensagem {message_id}: {e}")


def build_gmail_service(
    *,
    credentials_path: Optional[str] = None,
    token_pickle_path: Optional[str] = None,
    scopes_key: str = "modify",
):
    """Função de compatibilidade para manter compatibilidade com código existente."""
    service = GmailService(credentials_path, token_pickle_path, scopes_key)
    return service.get_service()

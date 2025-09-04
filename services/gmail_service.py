#!/usr/bin/env python3
"""
Gmail Service Factory — OAuth Desktop Flow (read/modify)
-------------------------------------------------------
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
from typing import Optional, List

from googleapiclient.discovery import build  # type: ignore
from google_auth_oauthlib.flow import InstalledAppFlow  # type: ignore
from google.auth.transport.requests import Request  # type: ignore

SCOPES_MAP = {
    "readonly": ["https://www.googleapis.com/auth/gmail.readonly"],
    "modify": ["https://www.googleapis.com/auth/gmail.modify"],
}


def build_gmail_service(
    *,
    credentials_path: Optional[str] = None,
    token_pickle_path: Optional[str] = None,
    scopes_key: str = "modify",
):
    creds_path = credentials_path or os.environ.get("GMAIL_CREDENTIALS_JSON")
    if not creds_path or not os.path.exists(creds_path):
        raise RuntimeError("GMAIL_CREDENTIALS_JSON inválido ou não encontrado.")

    token_path = token_pickle_path or os.environ.get("GMAIL_TOKEN_PICKLE", "token.pickle")
    scopes: List[str] = SCOPES_MAP.get(scopes_key, SCOPES_MAP["modify"])

    creds = None
    if os.path.exists(token_path):
        with open(token_path, "rb") as f:
            creds = pickle.load(f)

    if not creds or not hasattr(creds, "valid") or not creds.valid:
        if creds and hasattr(creds, "expired") and creds.expired and getattr(creds, "refresh_token", None):
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, scopes)
            creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as f:
            pickle.dump(creds, f)

    service = build("gmail", "v1", credentials=creds)
    return service

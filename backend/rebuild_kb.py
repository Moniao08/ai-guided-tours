#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from app.services.knowledge_service import KnowledgeBaseRetriever

print("Rebuilding knowledge base...")
retriever = KnowledgeBaseRetriever(db_path='./chroma_db_scenic')
retriever.load_data_from_json('./sdb.json')
print('Knowledge base rebuilt successfully!')
#!/usr/bin/env python

import argparse
import logging
import os
import sys

from dotenv import load_dotenv
from llama_index.core import (
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
)
from llama_index.core.extractors import TitleExtractor
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.settings import Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.anthropic import Anthropic
from llama_index.llms.ollama import Ollama
from llama_index.llms.openai import OpenAI
from llama_index.readers.web import SimpleWebPageReader
from llama_index.vector_stores.milvus import MilvusVectorStore

load_dotenv()
parser = argparse.ArgumentParser(
    prog="vf-rag",
    description="Detailed information about viel-falter.at project",
)
parser.add_argument("-v", "--verbose", action="store_true")
parser.add_argument("-d", "--debug", action="store_true")
parser.add_argument("-r", "--regenerate", action="store_true")
parser.add_argument(
    "-l", "--llm", choices=["ollama", "openai", "claude"], default="claude"
)
parser.add_argument(
    "-e",
    "--embed",
    choices=["m3", "nomic", "mxbai", "base", "openai"],
    default="openai",
)
args = parser.parse_args()

if args.verbose or args.debug:
    logging.basicConfig(
        stream=sys.stdout, level=logging.DEBUG if args.debug else logging.INFO
    )
    logging.getLogger().addHandler(logging.StreamHandler(stream=sys.stdout))

milvus_store = "http://localhost:19530"
dimensions = 1024
if args.embed == "m3":
    Settings.embed_model = HuggingFaceEmbedding(
        model_name="BAAI/bge-m3",
        cache_folder="/home/user/huggingface_cache",
    )
elif args.embed == "base":
    Settings.embed_model = HuggingFaceEmbedding(
        model_name="BAAI/bge-base-en-v1.5", cache_folder="/home/user/huggingface_cache"
    )
    dimensions = 768
elif args.embed == "nomic":
    Settings.embed_model = OllamaEmbedding(model_name="nomic-embed-text")
    dimensions = 512
elif args.embed == "mxbai":
    Settings.embed_model = OllamaEmbedding(model_name="mxbai-embed-large")
else:
    Settings.embed_model = OpenAIEmbedding()
    dimensions = 1536


if args.llm == "ollama":
    Settings.llm = Ollama(model="llama3.1", request_timeout=360.0)
elif args.llm == "openai":
    Settings.llm = OpenAI(model="gpt-4o-mini")
else:
    Settings.llm = Anthropic(model="claude-3-5-sonnet-20240620")

logging.log(level=logging.INFO, msg=args)
logging.log(level=logging.DEBUG, msg=os.environ)
logging.log(level=logging.DEBUG, msg=Settings.llm)
logging.log(level=logging.DEBUG, msg=Settings.embed_model)

if args.regenerate:
    pdf_documents = SimpleDirectoryReader("pdfs").load_data(show_progress=True)
    webpages = [
        "https://viel-falter.at/",
        "https://viel-falter.at/monitoring/ziele-vision/",
        "https://viel-falter.at/projektpartner/",
        "https://viel-falter.at/news/",
        "https://viel-falter.at/tagfalter-exkursion/",
    ]
    web_documents = SimpleWebPageReader(html_to_text=True).load_data(webpages)
    documents = pdf_documents + web_documents

    vector_store = MilvusVectorStore(
        uri=milvus_store, dim=dimensions, overwrite=True, collection_name=args.embed
    )
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    index = VectorStoreIndex.from_documents(
        documents=documents,
        # transformations=[
        #     SentenceSplitter(),
        #     TitleExtractor(),
        #     Settings.embed_model,
        # ],
        storage_context=storage_context,
        show_progress=True,
    )
else:
    vector_store = MilvusVectorStore(
        uri=milvus_store, dim=dimensions, collection_name=args.embed
    )
    index = VectorStoreIndex.from_vector_store(
        vector_store,
    )

query_engine = index.as_query_engine()


def ans(q):
    response = query_engine.query(q)
    print("\n#############################")
    print(f"Query: {q}")
    print("#############################")
    print(response)
    prompts_dict = query_engine.get_prompts()
    logging.log(level=logging.DEBUG, msg="=================== Prompts:")
    logging.log(level=logging.DEBUG, msg=prompts_dict)
    print("----------------------------")


# ans("Tell me about the goals and the project-partners " "of the viel-falter project")
# ans("Gib mir eine Liste aller Kooperationspartner")
# ans("What are latest news of the viel-falter project?")
# ans("What was the most found individual Tagfalterart in 2023?")
ans("Welche Tagfalterart wurde im Jahr 2023 in Tirol am öftesten gefunden?")
# ans("Wer ist Peter Klimek?")

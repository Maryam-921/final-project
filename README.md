
# Beyond Accessibility
## Faithful and Actionable Document Simplification for People with Dyslexia

An AI-powered document assistant that transforms everyday documents into clear, actionable steps while verifying that important information remains faithful to the original.

## Overview

Everyday documents, such as university notices, bank letters, recipes and official instructions, often contain important information that can be difficult to process for people with dyslexia.

Although AI-powered text simplification can improve readability, it can also unintentionally change, omit or introduce information. This is particularly concerning when documents contain critical details such as deadlines, amounts, conditions and instructions.

This project aims to address this challenge by orchestrating multiple pre-trained AI models to simplify documents, verify the accuracy of the generated content and transform information into practical, task-focused outputs.

The central objective is simple: **make information easier to understand without losing what matters.**


## Key Objectives

The system is being developed around three main objectives:

1. **Faithful Text Simplification:** Generate simpler versions of document content, verify each sentence against its original source and communicate reliability through trust labels.
2. **OCR Reliability:** Extract text from photographed documents using multiple OCR engines and investigate how recognition errors propagate through the simplification and verification pipeline.
3. **Multi-Document Understanding:** Combine information from 2–4 related documents into a consolidated checklist while identifying conflicting or inconsistent information.


## AI Pipeline

The project explores the orchestration of pre-trained models across different domains, including computer vision, natural language processing and potentially audio.

| Component | Technology / Model | Purpose |
|---|---|---|
| OCR | RapidOCR, EasyOCR | Extract text from photographed documents |
| Document Classification | Sentence embeddings | Identify document types |
| Text Simplification | Qwen 2.5 (local LLM) | Generate simplified content |
| Semantic Verification | Natural Language Inference (NLI) | Check whether simplified sentences preserve the original meaning |
| Similarity Checking | Sentence embeddings | Compare source and simplified content |
| Rule-Based Verification | Custom Python algorithms | Detect changes to dates, amounts, negations, conditions and instruction order |

The verification stage combines semantic analysis and rule-based checks to identify potentially significant changes. The system aims to assign trust labels and display the original text alongside its simplified version.

Model selection and rejection will be supported by experiments measuring performance, inference time and memory consumption.


## Evaluation

The project will investigate:

- Faithfulness of simplified text, including omissions, additions and meaning changes.
- Accuracy and reliability of verification labels.
- The propagation of OCR errors into generated outputs.
- The effectiveness of multi-document consolidation and conflict detection.
- Readability and comprehension as separate evaluation dimensions.
- The contribution of individual pipeline components through comparative experiments and ablation studies.


## Tech Stack

- **Language:** Python
- **AI / NLP:** Hugging Face Transformers, Sentence Transformers, Qwen 2.5, NLI models
- **OCR:** RapidOCR, EasyOCR
- **LLM Runtime:** Ollama
- **Backend / Interface:** To be finalised


## Project Structure

Under Design.

## Setup and Installation

Coming soon.

## Usage

Coming soon.

## Project Status

Under development.


*An undergraduate final-year project exploring the orchestration of pre-trained AI models to achieve a practical goal.*
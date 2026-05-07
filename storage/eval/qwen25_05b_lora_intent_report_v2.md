# Qwen2.5 LoRA 意图分类评测报告

## Summary

- Model: Qwen/Qwen2.5-0.5B-Instruct
- Adapter: adapters/qwen25_05b_intent_lora
- Input: data/sft/intent_test.jsonl
- Total: 350
- Correct: 350
- Accuracy: 1.0
- Macro-F1: 1.0

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 1.0 | 1.0 | 1.0 | 55 |
| order_query | 1.0 | 1.0 | 1.0 | 53 |
| return_refund | 1.0 | 1.0 | 1.0 | 53 |
| exchange_after_sale | 1.0 | 1.0 | 1.0 | 39 |
| invoice_query | 1.0 | 1.0 | 1.0 | 51 |
| product_consult | 1.0 | 1.0 | 1.0 | 48 |
| human_transfer | 1.0 | 1.0 | 1.0 | 51 |

## Error Cases

No error cases.
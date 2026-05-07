# Qwen2.5 LoRA 意图分类评测报告

## Summary

- Model: Qwen/Qwen2.5-0.5B-Instruct
- Adapter: adapters/qwen25_05b_intent_lora
- Input: data/sft/intent_test.jsonl
- Total: 20
- Correct: 20
- Accuracy: 1.0
- Macro-F1: 0.8571

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 1.0 | 1.0 | 1.0 | 1 |
| order_query | 1.0 | 1.0 | 1.0 | 6 |
| return_refund | 0.0 | 0.0 | 0.0 | 0 |
| exchange_after_sale | 1.0 | 1.0 | 1.0 | 3 |
| invoice_query | 1.0 | 1.0 | 1.0 | 3 |
| product_consult | 1.0 | 1.0 | 1.0 | 2 |
| human_transfer | 1.0 | 1.0 | 1.0 | 5 |

## Error Cases

No error cases.
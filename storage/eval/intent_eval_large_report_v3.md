# 7 类意图分类评测报告

## Summary

- Total: 350
- Correct: 349
- Accuracy: 0.9971
- Macro-F1: 0.9971

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 1.0 | 0.98 | 0.9899 | 50 |
| order_query | 0.9804 | 1.0 | 0.9901 | 50 |
| return_refund | 1.0 | 1.0 | 1.0 | 50 |
| exchange_after_sale | 1.0 | 1.0 | 1.0 | 50 |
| invoice_query | 1.0 | 1.0 | 1.0 | 50 |
| product_consult | 1.0 | 1.0 | 1.0 | 50 |
| human_transfer | 1.0 | 1.0 | 1.0 | 50 |

## Error Cases

- intent_large_0047 text=请问，订单OD20250001的快递到哪了怎么处理 label=logistics_query pred=order_query
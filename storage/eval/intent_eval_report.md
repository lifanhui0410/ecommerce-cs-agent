# 7 类意图分类评测报告

## Summary

- Total: 35
- Correct: 34
- Accuracy: 0.9714
- Macro-F1: 0.9711

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 1.0 | 1.0 | 1.0 | 5 |
| order_query | 1.0 | 0.8 | 0.8889 | 5 |
| return_refund | 1.0 | 1.0 | 1.0 | 5 |
| exchange_after_sale | 1.0 | 1.0 | 1.0 | 5 |
| invoice_query | 1.0 | 1.0 | 1.0 | 5 |
| product_consult | 0.8333 | 1.0 | 0.9091 | 5 |
| human_transfer | 1.0 | 1.0 | 1.0 | 5 |

## Error Cases

- intent_009 text=订单 OD20250002 是什么状态 label=order_query pred=product_consult
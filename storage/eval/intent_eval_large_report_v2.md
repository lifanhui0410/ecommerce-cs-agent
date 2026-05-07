# 7 类意图分类评测报告

## Summary

- Total: 350
- Correct: 346
- Accuracy: 0.9886
- Macro-F1: 0.9885

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 0.9259 | 1.0 | 0.9615 | 50 |
| order_query | 1.0 | 0.92 | 0.9583 | 50 |
| return_refund | 1.0 | 1.0 | 1.0 | 50 |
| exchange_after_sale | 1.0 | 1.0 | 1.0 | 50 |
| invoice_query | 1.0 | 1.0 | 1.0 | 50 |
| product_consult | 1.0 | 1.0 | 1.0 | 50 |
| human_transfer | 1.0 | 1.0 | 1.0 | 50 |

## Error Cases

- intent_large_0056 text=你好，我的订单现在处理到哪一步了怎么处理 label=order_query pred=logistics_query
- intent_large_0060 text=我的订单现在处理到哪一步了 label=order_query pred=logistics_query
- intent_large_0055 text=我的订单现在处理到哪一步了谢谢 label=order_query pred=logistics_query
- intent_large_0090 text=麻烦问一下，我的订单现在处理到哪一步了 label=order_query pred=logistics_query
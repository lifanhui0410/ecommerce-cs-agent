# 7 类意图分类评测报告

## Summary

- Total: 350
- Correct: 325
- Accuracy: 0.9286
- Macro-F1: 0.9282

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 1.0 | 0.76 | 0.8636 | 50 |
| order_query | 0.807 | 0.92 | 0.8598 | 50 |
| return_refund | 0.8772 | 1.0 | 0.9346 | 50 |
| exchange_after_sale | 1.0 | 1.0 | 1.0 | 50 |
| invoice_query | 1.0 | 1.0 | 1.0 | 50 |
| product_consult | 0.86 | 0.86 | 0.86 | 50 |
| human_transfer | 1.0 | 0.96 | 0.9796 | 50 |

## Error Cases

- intent_large_0002 text=请问，订单OD20250001的物流到哪了 label=logistics_query pred=order_query
- intent_large_0056 text=你好，我的订单现在处理到哪一步了怎么处理 label=order_query pred=product_consult
- intent_large_0031 text=麻烦问一下，货物现在是什么状态 label=logistics_query pred=order_query
- intent_large_0060 text=我的订单现在处理到哪一步了 label=order_query pred=product_consult
- intent_large_0307 text=我不想和机器人说了 label=human_transfer pred=product_consult
- intent_large_0055 text=我的订单现在处理到哪一步了谢谢 label=order_query pred=product_consult
- intent_large_0041 text=请问，物流现在是什么状态谢谢 label=logistics_query pred=order_query
- intent_large_0293 text=家居用品支持七天无理由吗怎么处理 label=product_consult pred=return_refund
- intent_large_0046 text=订单OD20250002的快递到哪了帮我看下 label=logistics_query pred=order_query
- intent_large_0038 text=麻烦问一下，快递现在是什么状态 label=logistics_query pred=order_query
- intent_large_0050 text=你好，订单OD20251234的包裹到哪了 label=logistics_query pred=order_query
- intent_large_0021 text=物流现在是什么状态谢谢 label=logistics_query pred=order_query
- intent_large_0028 text=请问，物流现在是什么状态帮我看下 label=logistics_query pred=order_query
- intent_large_0300 text=美妆个护商品能退吗谢谢 label=product_consult pred=return_refund
- intent_large_0274 text=家居用品支持七天无理由吗帮我看下 label=product_consult pred=return_refund
- intent_large_0011 text=订单OD20250001的包裹到哪了谢谢 label=logistics_query pred=order_query
- intent_large_0261 text=麻烦问一下，家居用品支持七天无理由吗 label=product_consult pred=return_refund
- intent_large_0301 text=我不想和机器人说了怎么处理 label=human_transfer pred=product_consult
- intent_large_0283 text=家居用品支持七天无理由吗 label=product_consult pred=return_refund
- intent_large_0040 text=帮我查一下货物进度帮我看下 label=logistics_query pred=product_consult
- intent_large_0273 text=美妆个护商品能退吗 label=product_consult pred=return_refund
- intent_large_0090 text=麻烦问一下，我的订单现在处理到哪一步了 label=order_query pred=product_consult
- intent_large_0289 text=美妆个护商品能退吗帮我看下 label=product_consult pred=return_refund
- intent_large_0044 text=订单OD20251234的物流到哪了谢谢 label=logistics_query pred=order_query
- intent_large_0047 text=请问，订单OD20250001的快递到哪了怎么处理 label=logistics_query pred=order_query
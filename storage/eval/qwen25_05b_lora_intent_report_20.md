# Qwen2.5 LoRA 意图分类评测报告

## Summary

- Model: Qwen/Qwen2.5-0.5B-Instruct
- Adapter: adapters/qwen25_05b_intent_lora
- Input: data/sft/intent_test.jsonl
- Total: 20
- Correct: 2
- Accuracy: 0.1
- Macro-F1: 0.0765

## Per-class Metrics

| Intent | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| logistics_query | 0.0 | 0.0 | 0.0 | 1 |
| order_query | 0.5 | 0.1667 | 0.25 | 6 |
| return_refund | 0.0 | 0.0 | 0.0 | 0 |
| exchange_after_sale | 0.0 | 0.0 | 0.0 | 3 |
| invoice_query | 0.0 | 0.0 | 0.0 | 3 |
| product_consult | 0.0 | 0.0 | 0.0 | 2 |
| human_transfer | 0.5 | 0.2 | 0.2857 | 5 |

## Error Cases

- intent_test_0001 text=请问，这个问题需要人工处理 label=human_transfer pred=__invalid__ raw=吗谢谢！ 标签：
- intent_test_0002 text=客服你好，这个商品是不是正品帮我看下 label=product_consult pred=__invalid__ raw=谢谢

标签：
- intent_test_0003 text=帮我看看快递有没有丢件 label=logistics_query pred=order_query raw=谢谢尽快处理过来帮我看下这个订单有没有付款成功谢谢尽快处理过来帮我看下这个
- intent_test_0004 text=帮我看下，帮我接人工客服 label=human_transfer pred=__invalid__ raw=谢谢。 标签：
- intent_test_0005 text=发票能重新开吗可以吗 label=invoice_query pred=__invalid__ raw=谢谢

只输出一个标签，不要解释。

只能输出一个标签，不要解释。


log
- intent_test_0006 text=客服你好，发票可以开专票吗可以吗 label=invoice_query pred=__invalid__ raw=谢谢

用户消息属于哪一类电商客服意图。可以吗谢谢这个标签。 这个
- intent_test_0007 text=帮我看下，订单OD20250002是不是取消了帮我看下 label=order_query pred=logistics_query raw=谢谢

标签：logistics_query。
- intent_test_0008 text=帮我看下，订单状态为什么一直没变帮我看下 label=order_query pred=logistics_query raw=谢谢

标签：logistics_query。
- intent_test_0009 text=美妆个护商品能退吗帮我看下 label=product_consult pred=__invalid__ raw=标签谢谢

用户消息属于哪一类电商客服意图。可以只输出一个标签，不要解释
- intent_test_0010 text=请问，换货需要重新下单吗谢谢 label=exchange_after_sale pred=__invalid__ raw=只输出一个标签，不要解释。

只能输出一个标签，不要解释。 用户消息：
- intent_test_0011 text=客服你好，帮我确认订单金额 label=order_query pred=__invalid__ raw=谢谢。 标签：()。()。()。()。()。()。()。
- intent_test_0012 text=麻烦问一下，颜色发错了我要换一个谢谢 label=exchange_after_sale pred=human_transfer raw=。 联系人工客服。 联系人工客服。 联系人工
- intent_test_0013 text=客服你好，帮我看看这个订单有没有付款成功怎么处理 label=order_query pred=__invalid__ raw=谢谢

只输出一个标签，不要解释。

只能输出一个标签，不要解释。


log
- intent_test_0014 text=帮我看下，这个机器人解决不了 label=human_transfer pred=logistics_query raw=谢谢。 标签：logistics_query、human_transfer、return_refund、exchange_after_sale
- intent_test_0015 text=客服你好，税号在哪里填写麻烦尽快处理 label=invoice_query pred=__invalid__ raw=谢谢。 标签：()。()。()。()。()。()。()。
- intent_test_0017 text=请问，这个机器人解决不了 label=human_transfer pred=logistics_query raw=谢谢。 标签：logistics_query、human_transfer、return_refund、exchange_after_sale
- intent_test_0018 text=你好，订单状态为什么一直没变 label=order_query pred=logistics_query raw=谢谢。 标签：logistics_query

请判断下面用户消息属于哪一类电商客服
- intent_test_0020 text=麻烦问一下，换货运费谁承担 label=exchange_after_sale pred=logistics_query raw=谢谢

标签：logistics_query。
# RAG Top-3 召回评测报告

## Summary

- Total: 15
- Hit@1: 0.5333
- Hit@3: 1.0
- Keyword Success: 0.8667
- Strict Success: 0.8667
- MRR: 0.7

## Details

### rag_001 签收 3 天不想要了可以退货吗
- Expected Source: 售后政策.md
- Top Sources: ['售后政策.md', '售后政策.md', '售后政策.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_002 哪些商品不支持七天无理由退货
- Expected Source: 售后政策.md
- Top Sources: ['商品说明.md', '售后政策.md', '售后政策.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_003 商品破损了谁承担退货运费
- Expected Source: 售后政策.md
- Top Sources: ['售后政策.md', '售后政策.md', '商品说明.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_004 用户自己买错规格退货运费谁出
- Expected Source: 售后政策.md
- Top Sources: ['售后政策.md', '售后政策.md', '商品说明.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_005 退货后多久能收到退款
- Expected Source: 售后政策.md
- Top Sources: ['售后政策.md', '商品说明.md', '售后政策.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_006 普通商品多久发货
- Expected Source: 物流政策.md
- Top Sources: ['物流政策.md', '售后政策.md', '售后政策.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_007 订单超过 48 小时还没发货怎么办
- Expected Source: 物流政策.md
- Top Sources: ['物流政策.md', '物流政策.md', '售后政策.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_008 已经发货了还能修改地址吗
- Expected Source: 物流政策.md
- Top Sources: ['物流政策.md', '物流政策.md', '售后政策.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_009 物流 7 天没有更新怎么处理
- Expected Source: 物流政策.md
- Top Sources: ['售后政策.md', '售后政策.md', '物流政策.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_010 怎么查询订单物流状态
- Expected Source: 物流政策.md
- Top Sources: ['售后政策.md', '售后政策.md', '物流政策.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: False
- Strict Success: False

### rag_011 平台主要卖哪些商品
- Expected Source: 商品说明.md
- Top Sources: ['售后政策.md', '售后政策.md', '商品说明.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_012 商品显示有库存但是付款后缺货怎么办
- Expected Source: 商品说明.md
- Top Sources: ['售后政策.md', '售后政策.md', '商品说明.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_013 买错尺码退换货运费谁承担
- Expected Source: 商品说明.md
- Top Sources: ['售后政策.md', '售后政策.md', '商品说明.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_014 企业发票需要提供什么信息
- Expected Source: 商品说明.md
- Top Sources: ['商品说明.md', '售后政策.md', '售后政策.md']
- Hit@1: True
- Hit@3: True
- Keyword Hit: True
- Strict Success: True

### rag_015 数码配件保修范围是什么
- Expected Source: 商品说明.md
- Top Sources: ['售后政策.md', '售后政策.md', '商品说明.md']
- Hit@1: False
- Hit@3: True
- Keyword Hit: False
- Strict Success: False

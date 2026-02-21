# 中诚信报告自动生成接口

## 接口说明 ##
>中诚信报告自动生成接口
> 


## 接口地址 ##
> http://183.195.106.186:5004/gen_report
## 请求方式 ##
> POST

## 业务请求参数 ##
| 参数名称 | 类型 | 非空约束 | 备注说明|
|--| ------ | ------ |-----|
| industry_description | string | M | 行业描述 |
| enterprise | string | M | 公司名称 |
| report_type | string | M | 报表类型 |
| report_data | list | M | 报表数据 |
| analyze_subject | string | M | 需要分析的主题 |
| sentiment | string | M | 情感倾向 |

> industry_description为报告中"行业经济环境"的"供需关系"中的内容。
> enterprise为公司名称。如：河钢集团
> report_type为报告中的一些财务数据表格的小标题。取值范围：财务概况，盈利能力，资产质量与资本结构，现金流及偿债情况，本部情况
> report_data为对应于report_type的财务数据表格。每行为一个列表。整个表格是由行组成的二维列表。举例(内容有删减)：

```
[['资产质量与资本结构', '2019', '2020', '2021'],
['货币资金', '535.12', '357.17', '368.95'],
['交易性金融资产', '145.77', '169.67', '204.93'],
['存货', '336.33', '305.04', '429.07']]
```

> 注意第一行第一列如果为空的话，要把report_type放在这个位置。
> analyze_subject一般来说是对应于report_type的。取值范围：财务风险，盈利能力，资产质量与资本结构，现金流及偿债情况，本部情况
> sentiment为生成评论的情感倾向，取值范围：正面，负面，中性。

```shell
ASSETS_QUALITY_DETAIL # 资产质量与资本结构
PROFITABILITY_DETAIL # 盈利能力
CASH_DEBT_DETAIL # 现金流及偿债情况
BASE_DES # 本部情况
```

## 响应数据 ##
> 获取数据成功时，返回的 ***data*** 是一个 ***JSON*** 对象 ，结构如下  
> 
| 参数名称 | 类型 | 非空约束 | 备注说明|
| -- | ------ | ------ |-----|
| response | string | M | 生成的分析结果 |

 
>__响应参数示例__     
> 
```json
{"category_150_id": 129}
```
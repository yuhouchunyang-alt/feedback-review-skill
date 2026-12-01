# 分析文件与输入格式

## 反馈输入

~~~json
{
  "schema_version": 1,
  "dataset_name": "本批反馈",
  "data_kind": "synthetic",
  "records": [
    {
      "id": "F001",
      "scenario": "文档摘要",
      "text": "希望有三条摘要的输入例子。",
      "context": "用户没有写输出要求。",
      "facts": {"output_constraints_missing": true}
    }
  ]
}
~~~

data_kind取synthetic或user_provided。id必须唯一，text保留原话。context可为空字符串，facts可为空对象。facts只写从输入或明确业务材料能确认的事实。

## AI生成的analysis.json

~~~json
{
  "schema_version": 1,
  "input_digest": "复制task_bundle.json中的指纹",
  "analyst": "如实填写本次分析者",
  "analysis_method": "agent",
  "groups": [
    {
      "id": "G001",
      "title": "用户缺少摘要格式示例",
      "category": "使用指引",
      "severity": "中",
      "source_ids": ["F001"],
      "reason": "补充信息明确未写输出要求。",
      "evidence": [
        {"record_id": "F001", "quote": "用户没有写输出要求。"}
      ],
      "faq_id": "FAQ001",
      "suggestion": "提供完整输入示例并观察用户是否完成任务。",
      "missing_information": [],
      "needs_product_review": false
    }
  ]
}
~~~

不要在AI文件里自行填写频次或通过率，脚本会从source_ids计算。每个source_id只出现在一个组，且必须有一条对应evidence。quote必须是该记录text或context中的连续原文。

分类取policy.json中的六类。severity取高、中、低。faq_id取现有编号或null。needs_product_review为布尔值。

## 人工复核

finish生成的人工复核.json包含输入与分析指纹，复制后逐组编辑。reviewer填写自己的角色，decision可取pending、confirmed、needs_edit。需要修改时填写note，再用finish加--review生成新目录。AI分析修改后，旧复核记录会因指纹变化被拒绝，需重新复核。

工具无法识别填表者真实身份，文件中的复核署名由操作者负责，演示时应如实说明是谁作出的判断。

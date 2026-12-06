# 协作协议测试

`fuzzer.py` 用 Atheris 启动 libFuzzer，为 Python 目标采集覆盖率。输入由
`harness.py` 转成项目参数、版本组合和任务事件序列。

`mutator.py` 生成有效项目、协调一致的版本和可执行的任务序列，再对字段或
事件执行插入、删除、重排和交叉。保留一部分字节变异用于探索边界。Harness
对交接后结案、超时后补齐结案和补正后通过执行独立断言，libFuzzer 用这些
分支的覆盖率反馈保留输入。

模板和版本用正式脚本校验，GitHub 与 BitOS 用本地 mock。常规回归测试额外用
临时 Git 仓库验证发布分支和递归克隆。

## 运行

从章程仓根目录运行。使用有 Atheris 2.2.2 wheel 的 Python，已验证 macOS ARM64
的 Python 3.9。

```sh
test_dir=$(mktemp -d /tmp/constitution-tests.XXXXXX)
python3 -m venv "$test_dir/env"
"$test_dir/env/bin/python" -m pip install -r tests/requirements.txt
mkdir "$test_dir/corpus"
PYTHONDONTWRITEBYTECODE=1 "$test_dir/env/bin/python" tests/fuzzer.py \
  -seed=5532 -runs=25000 -max_len=4096 -artifact_prefix="$test_dir/" \
  "$test_dir/corpus" tests/corpus
PYTHONDONTWRITEBYTECODE=1 "$test_dir/env/bin/python" tests/tests.py
```

新增语料与失败样本保存在临时目录。将失败样本的路径单独传给 `tests/fuzzer.py`
即可重放。

`--raw-mutation` 使用 libFuzzer 的默认字节变异，可在相同 harness、语料和轮数下
对照。`--replay-corpus <目录>` 统计保留语料触发的流程结果。

## 条款覆盖

`python3 tests/rule_coverage.py --all` 逐段列出章程四份文档的标题、正文和示例，
运行关联的回归测试并报告断言覆盖的内容。一个段落包含多个要求时，
`rule_evidence.jsonl` 列出该测试验证的行为及其余待验证项。原文改变后，旧关联
进入复核，修改后的正文会列为待验证。

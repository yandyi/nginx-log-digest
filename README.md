# 访问日志错误率日报

对一份 Nginx 默认组合格式访问日志进行离线汇总，支持普通文件和以 `.gz` 结尾的轮转日志。适合在每天轮转后统计上一份日志中的状态码分布和服务端错误。

## 快速使用

使用 Python 3.10 及以上版本，在仓库根目录执行。

```bash
python -m pip install -r requirements-digest.txt
python digest.py sample.txt
python digest.py /var/log/nginx/access.log.2.gz --alert-percent 5
python -m unittest test_digest
```

样例包含三次请求，其中两次访问 `/orders` 分别返回 502 和 503。合并查询参数不同的请求后，报告摘录如下。

```json
{
  "requests": 3,
  "skipped": 0,
  "error_percent": 66.667,
  "top_5xx": {"/orders": 2}
}
```

错误率按服务端错误数除以有效请求数计算。仅展示错误次数最多的五条路径。报告覆盖整个输入文件，不按日期过滤。路径本身可能含业务标识，分享前请检查。

| 退出码 | 含义 |
| --- | --- |
| 0 | 汇总成功，未触发阈值 |
| 2 | 错误率达到或超过指定百分比 |
| 3 | 读取失败或没有有效记录 |

不匹配的行计入 `skipped`，不参与分母计算。若跳过比例较高，请先检查日志格式。省略阈值时只生成报告。

## 来源与改动

基于 [Binh Le 的 ngxtop](https://github.com/lebinh/ngxtop/tree/6f1c2c58768e52bbdffc7ef117b2f9c0ab8f1ca6) 二次开发。复用原日志模板及变量规则，新增分字段匹配、压缩文件读取、错误路径聚合、退出码、样例和测试。保留[原工具说明](README.rst)及[许可证](LICENSE.txt)。

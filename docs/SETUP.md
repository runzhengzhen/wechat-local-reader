# 首次设置与密钥来源

如果已经拥有自己账号的 `all_keys.json`，可以直接使用 `sync --keys`；无需调试微信。
文件格式为 salt 十六进制到 32 字节 AES 密钥的映射，上游的 `{key, mode, dbs}` 结构也兼容。
本仓库不提供任何真实密钥或数据库。

## 可选的首次采集

仅用于自己有权读取的本机账号。先阅读这些步骤再决定是否执行。
此流程基于 [已署名的 MIT 上游](../THIRD_PARTY_NOTICES.md)，不是绕过微信登录。

1. 安装可选依赖：`.venv/bin/python -m pip install -e '.[capture]'`。
2. 用 `python -m wechat_local_reader inspect` 识别账号，设置 `WX_UID` 为选中的目录名。
3. 自行执行 `.venv/bin/python tools/prepare_debug_copy.py --approved`。
   脚本复制 `/Applications/WeChat.app` 到外部私人目录的 `debug-app/WeChat.app`，
   保留 app-sandbox，对副本增加 get-task-allow 后重新签名。原版不会被修改。
   它会拒绝覆盖已存在的调试副本，不会关闭 SIP。
4. 在另一个终端中启动采集器，再手动启动上述副本。若 Frida 需要管理员权限，由你本人使用
   `sudo` 并在系统提示中输入密码，不把密码给 Agent，也不要把密码写进命令。
   使用绝对路径指向刚创建的虚拟环境：

   ```sh
   sudo env WX_UID=ACCOUNT_DIRECTORY WLR_DATA_DIR=/absolute/private/data \
     /absolute/path/to/repo/.venv/bin/python /absolute/path/to/repo/tools/capture_key.py --approved --seconds 120
   ```

   `WLR_DATA_DIR` 必须与准备副本时一致。不要指向代码仓库或原始数据容器。
   采集器仅匹配这个调试副本的可执行文件，并在脚本内部再次核对路径。
   在微信打开数据库并调用密钥派生函数时捕获候选参数；已有进程可能不会再次调用。
   如果另一个微信进程阻止副本启动，由你在微信里正常退出后再尝试；脚本不会强杀进程。
   登录、扫码或手机确认都由你本人完成。捕获结束会卸载钩子并 detach。
5. 以普通用户运行以下命令，使用一致的 `WX_UID` 和 `WLR_DATA_DIR`：

   ```sh
   export WX_UID=ACCOUNT_DIRECTORY
   export WLR_DATA_DIR=/absolute/private/data
   .venv/bin/python tools/upstream/extract_salts.py
   .venv/bin/python tools/upstream/derive_all.py
   .venv/bin/python -m wechat_local_reader sync --account "$WX_UID"
   ```

`capture/` 里的候选值、页面和 `all_keys.json` 都属于秘密。文件只保存在外部私人目录。
该流程依赖微信内部实现，不保证其他版本适用。若版本更新导致失败，保留诊断的概要信息，
不要提交密钥、数据库页面、真实聊天记录或完整内存转储。

## 读取覆盖范围

- 仅处理选中账号在这台电脑上的数据库，不会从手机补齐历史。
- 已解密的库应用通过校验的已提交 WAL 帧，未提交或截断尾部不进入结果。
- 多库读取是逐库稳定快照，不是微信所有库在同一纳秒的全局事务。
- 引用消息仅输出当前消息标题；被引用原文仍需从对应历史消息查证。
- 不自动下载媒体、不 OCR、不转写音频；媒体内容的完整性不能由文本索引保证。
- 发送者从每个分片的 Name2Id 解析。无法确定时保留未知，不猜测为本人或对方。
  如账号目录命名不同，可在同步时用 `--self-id` 指定自己的微信内部用户名。

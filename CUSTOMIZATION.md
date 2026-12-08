# 二开工作流（MOVO）

上游：`himovo/movo`（官方） · 你的 fork：`Geek-Icebreaker/movo`（`origin`）

```
upstream/main ──●──●──●──────────►  只读镜像，快进同步
                          ╲
main (本地镜像) ───────────●       只允许 --ff-only，永不提交
                            ╲
dev (二开集成)  ●──●──●──────●──●   所有定制提交 + 上游合并提交
                 ╲   ╱
        feat/xxx   ●●              临时特性分支，合回 dev 后删除
```

## 日常命令

| 场景 | 命令 |
| --- | --- |
| 同步上游 | `./scripts/sync-upstream.sh` |
| 开新特性 | `git switch dev && git switch -c feat/xxx` |
| 推二开代码 | `git push` → 自动推 `origin/dev` |
| 看自己改了什么 | `git log --oneline main..dev` |
| 看改过哪些上游文件 | `git diff --stat main...dev` |
| 只看某文件的上游改动对撞风险 | `git log --oneline main..dev -- path/to/file` |
| 构建 / 发版 | **必须从 `dev` 出**：`git checkout dev && docker compose build` |
| 打自己的版本号 | `git tag custom-v1.0.0-based-on-$(git describe --tags --abbrev=0 main)` |

## 硬约束

- **不要在 `main` 上提交。** `main` 是上游镜像；一旦有本地提交，`--ff-only` 会失败，等于自己给自己制造冲突。已用 `.git/hooks/pre-commit` 强制拦截（`main` 上提交直接报错）。
- **构建/发版必须基于 `dev`。** fork 的默认分支是 `main` = 原版上游。CI、Dockerfile 的构建来源、部署脚本如果默认拉 `main`，你会发布出一个**没有二开代码的原版**。CI 里显式写 `dev`，或把 fork 默认分支改成 `dev`。
- **`dev` 永不合并回 `main`。** 数据流单向：`upstream/main → main → dev`。
- **不要在 `dev` 上 rebase。** `dev` 已推到 fork，rebase 会重写历史，后续上游合并不可能再对齐。只用 merge。
- 已开启 `rerere`：同一种冲突解过一次，下次上游再动同一处会自动复用你的解法。**不要关掉它。**

## 降冲突的写法（按优先级）

1. **新增文件 > 新增函数 > 修改已有行。** 定制的 service / API 路由 / 前端页面尽量新建文件，用注册表或入口文件挂进去。
2. 不可避免要改上游文件时，用标记包住，且一段改动只出现在一处：
   ```python
   # >>> CUSTOM:order-approval >>>
   if settings.enable_custom_approval:
       ...
   # <<< CUSTOM:order-approval <<<
   ```
   `grep -rn ">>> CUSTOM" .` 一秒定位全部侵入点。
3. **配置走 `.env`**，不改上游默认常量；新增 key 同步写进 `.env.example` 的 CUSTOM 段。
4. **依赖单独放**：新增第三方包写 `requirements.custom.txt` / 独立的 lockfile，别混进上游 `requirements.txt`，否则每周都要解一次冲突。
5. **数据库迁移新建文件**：不要改 `services/chat-api/app/migrations/` 里已有的模块，新加 `custom_xxx.py` 并单独注册。
6. **前端**：不批量改 `apps/*/src` 里的公共组件（上游动得最勤），优先新增视图 / 组合式函数 / 独立路由文件。

## 定制台账（每次改动上游文件就记一行）

| 上游文件 | 改了什么 | 标记 | 风险 |
| --- | --- | --- | --- |
| `services/chat-api/app/main.py` | 挂载 custom 路由 | `CUSTOM:custom-api` | 低 |
| `services/chat-api/app/services/external_tools.py` | HTTP 工具按当前用户注入身份 JWT（最后合并）+ `action_id` 透传 | `CUSTOM:agent-platform-identity` | 中高 |
| `services/chat-api/app/enterprise_capabilities/tools/service.py` | 向 `execute_runtime` 传 `action_id` | `CUSTOM:agent-platform-identity` | 低 |

## 版本标识

每次合并后打一个自己的 tag，方便回滚和定位基线：

```bash
git tag custom-v1.0.0-based-on-$(git describe --tags --abbrev=0 main)
```

构建产物里也建议写入：`MOVO_UPSTREAM_BASE=$(git describe --tags --abbrev=0 main)`。

## 许可证提醒（MOVO Community License = Apache-2.0 + 附加条件）

- ✅ 商用、内部部署、二次开发、作为企业方案的一部分交付：允许。
- ❌ **多租户 SaaS 对外提供**：需要单独的书面商业授权。
- ❌ **OEM / 白标 / 换牌销售**：需要单独的书面商业授权。
- ❌ **不得移除或修改 `apps/user-web/`、`apps/admin-web/` 里的 MOVO logo 与版权声明**（仅用后端不受此限）。

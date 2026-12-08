# 首轮 WhatsApp / Telegram 话术政策

## 2026-12-08：V4.2 整理首联统一入口
整理首联Skill是唯一维护的总入口；旧整理Skill、整客Skill和首联Skill均兼容指向它。每次首联生成前读取 `.agents/skills/multihub-organize-first-touch/SKILL.md` 当前版本。V4.2 固定商业机会型图、真实业务优势与 AI 实测逐项对应、证据导出的可选量化指标及配套话术；逐客户记录版本、规则提交及 QA。仅覆盖旧有首联商业呈现与文案表达的冲突部分，不覆盖更严格的 PRELOCK、真实性、联系权限、渠道、历史去重和人工审核。缺证据不编造，未测不填零，不自动发送。未部署运行时校验前不得声称已全自动强制执行。


## 用户追加：自动去重与精做证据图（2026-10-24）

每批已发给用户的客户自动落入“已提供”去重台账；用户下一条要下一批或切换话题也不得重复提供。已提供不等于已联系或已回复。精做旧客户保留原编号，不新增计数，拒绝联系的对象始终排除。

用户说“精做”时，按 `.codex/skills/geo-outreach-copy/references/precision-evidence.md` 直接完成行业/公司深研、真实证据图和配图首联。图的用途是让对方快速看懂一个有证据的实际问题；事实、业务影响推断和建议必须区分。不得伪造网页、搜索或AI截图，不得凭局部页面断言整站缺失、排名不佳或客户流失。

未确认营销接收人时，可以引用已经核查的页面事实并附图，CTA仍只确认商务接收人，不同时推销未做的搜索检查。真实搜索/AI差距仍须实际测试与留证，原PRELOCK及正式配额不变。成图、话术、来源和原始证据一起存入Google Drive；实际代发必须走可用的已授权发送连接，素材备好不记为已联系。

本阶段只做 research → prepare draft → human review，绝不发送。Buyer Priority Rating 衡量潜客，不得与 message_quality 混用。

## 写作前

只读取 prospect record 已有的官网、买家查询、竞品/可见性、决策人、活跃度和 PRELOCK 证据；不在写话术时重新研究，也不补猜测。每个可核验陈述都要能回指 evidence id、来源 URL 与证据状态。

- 先检查当前所选联系入口的 `outreach_route`，不要用另一条入口的证据。客服、售后、订单、预订和演示机器人入口不生成开发推荐话术。只知道有 WA、自动欢迎、产品销售客服或真人归属未知时，`message_intent=recipient_check`：透明说明服务身份，只问是否能联系负责营销/获客的人，不同时推销搜索检查。官网商务/负责人入口与真人可达证据齐全后才用 `message_intent=buyer_search`。销售号码本身不等于决策人号码。
- PRELOCK_REVIEW：在确认商务接收人后，只请求许可去测试一个真实买家搜索；未确认时先做上述接收人确认。不能说已发现竞品差距、已检查可见度、客户正在流失或已有 GEO 问题。未测试的查询、竞品与 visibility gap 必须留空。
- PRELOCK_PASS + 已测试查询及可见性证据：可以用一条实际 query observation 和真实竞品比较，轻描淡写地给出结果，并问是否发送 exact query / comparison。没有这些证据时仍用 REVIEW 模式。

## 消息风格

- WhatsApp/TG 首条目标 25–45 词；通常 20–55 词，硬上限 60 词；葡语/西语最多 65 词。最多 2–3 个短段落。
- 用 prospect 市场的自然语言。Track A 说“买家搜索这种服务时会看到什么”；Track B 用“附近找 vape 店”“找本地葡萄酒配送”这种简单说法。
- 一句短服务身份说明；默认无需填姓名（例如 I help local shops… / Ajudo lojas…），仅在用户要求时保留 [Your Name]。不造姓名、不装成顾客。
- 先提一个有来源的具体业务事实，再连接买家场景。不要夸赞、堆服务、解释 GEO/SEO，也不默认提 AI Search。
- 每条消息只留一个低摩擦 CTA，能用 Yes / Sure / Sim 回答。接收人确认不能同时请求搜索检查。用具体顾客场景，避免抽象的 buyer searches / one search check。禁止首条索要审计/PDF、报价或会议。
- WhatsApp 语气直接自然；Telegram 技术客群可稍直接。不能装熟或滥用行话。

## 禁止与审查

禁止研究员口吻（如 “I am analyzing how buyers find…” / “Estou analisando como compradores encontram…”）、空泛的 organic discovery/visibility optimization 话术、无证据夸赞、恐惧式断言和未测试的搜索结果。不要机械逐字翻译模板。

内部生成 observation-first 与 buyer-query-first 两稿；按证据、个性化、自然度、压缩、单 CTA、低摩擦、少推销、少行话、主张安全逐项审查。通用稿（换公司名仍完全适用）必须重写。确定性约束由代码校验，语义判断由 reviewer 做；最多重写两次。

- 90–100：PASS / 可供人工检查。
- 80–89：至少重写一次；重写后仍有硬问题则 MESSAGE_REVIEW_REQUIRED。
- <80：拒绝并重写。两次仍未过门，输出 MESSAGE_REVIEW_REQUIRED，不伪装成 ready。
- 任何无证据事实、虚构竞品/query/gap、REVIEW 越权、多个 CTA、假姓名、冒充顾客或假称测试过搜索，均为硬失败，不看总分。

输出 outreach.language、channel、message_mode、recommended_first_message、cta、personalization_fact、buyer_query_used、visibility_evidence_used、message_candidates 与 message_quality。REVIEW 时 buyer_query_used 必须为 null，visibility_evidence_used 必须为 false。

WhatsApp 仅认明确的 WhatsApp 直聊链接；电话不能升级为 WA。Telegram 必须是经核验的真人/企业账号直聊页，群、频道、bot、邀请和分享页均不能作为直聊入口。联系路由不合格时不生成可发送话术。

## Mandatory Humanizer review

Apply `.codex/skills/humanizer/SKILL.md` and `system/conversation-copy-policy.md`
to every prospect-facing draft. The conversation policy governs warm replies,
case delivery and X comments; do not reuse cold first-touch scripts in those stages.

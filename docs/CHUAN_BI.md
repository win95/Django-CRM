# Checklist chuẩn bị — Agent + BottleCRM + OpenMausBot

Tài liệu để **bạn chuẩn bị từng mục**, xem dần trên Git. Không cần làm hết một ngày.

Liên quan:

- Fork CRM (Lark + agent_bridge): repo này
- MCP tools: https://github.com/win95/bottlecrm-mcp
- OpenMausBot: https://github.com/milind-soni/OpenMausBot

---

## A. Hạ tầng CRM (bắt buộc)

| # | Việc | Ghi chú | Xong?
|---|------|---------|------|
| A1 | CRM self-host hoặc hosted chạy ổn | HTTPS public nếu nhận webhook | ☐ |
| A2 | Celery + Redis chạy | `agent_bridge` / `lark_bridge` cần worker | ☐ |
| A3 | Deploy đúng fork có `lark_bridge` + `agent_bridge` | Không dùng image upstream thuần nếu cần bridge | ☐ |
| A4 | `INSTALLED_APPS` có `lark_bridge`, `agent_bridge` | Xem `docs/SETTINGS_WIRE.md` | ☐ |
| A5 | `migrate agent_bridge` (+ `lark_bridge` nếu dùng) | | ☐ |
| A6 | Copy env từ `backend/.env.example` (khối crm_lark) | Không commit secret | ☐ |

**URL cần nhớ**

- API base: `https://<crm-host>`
- Health agent: `GET /api/agent-bridge/health/`
- Webhook agent: `POST /api/agent-bridge/webhook/`
- Webhook Lark: `POST /api/lark-bridge/webhook/`
- OpenAPI: `https://<crm-host>/schema/`

---

## B. Danh sách agent trên CRM (roster)

Tạo **1 user CRM / 1 agent** (role member/sales, **không** admin).

| # | Email gợi ý | Việc chính | Profile ID (điền sau) | Xong?
|---|-------------|------------|----------------------|------|
| B1 | `coach-agent@yourco.com` | Nhắc task / deal stalled | | ☐ |
| B2 | `research-agent@yourco.com` | Research lead/deal → note | | ☐ |
| B3 | `content-agent@yourco.com` | Brief content, task `[MKT]` | | ☐ |
| B4 | `lifecycle-agent@yourco.com` | Nurture / follow-up task | | ☐ |
| B5 | `claude-agent@yourco.com` | Worker chung `agent_bridge` (nếu chỉ 1 engine) | | ☐ |

Quy ước:

- Task title prefix: `[COACH]`, `[RESEARCH]`, `[MKT]`, `[LIFE]`
- Giao việc = **Assign** đúng user agent trên Task
- Kết quả xem trong description (`## Agent result`) hoặc note

---

## C. Token & bảo mật

| # | Việc | Env / chỗ lưu | Xong?
|---|------|---------------|------|
| C1 | PAT cho từng agent **hoặc** 1 PAT worker | Settings → API Tokens → `bcrm_pat_…` | ☐ |
| C2 | `BOTTLECRM_AGENT_TOKEN` trên server bridge | PAT user agent | ☐ |
| C3 | `BOTTLECRM_API_BASE` | Origin API (self-host hoặc api.bottlecrm.io) | ☐ |
| C4 | `AGENT_EMAILS` | csv email agent, vd. `coach-agent@…,research-agent@…` | ☐ |
| C5 | `AGENT_PROFILE_IDS` (khuyến nghị) | uuid profile, csv | ☐ |
| C6 | `BOTTLECRM_WEBHOOK_SECRET` | Trùng secret webhook CRM | ☐ |
| C7 | `ANTHROPIC_API_KEY` (tuỳ) | Không có key → local brain demo | ☐ |
| C8 | Không commit `.env` / không dán PAT vào chat public | | ☐ |

---

## D. Webhook CRM → agent_bridge

| # | Việc | Xong?
|---|------|------|
| D1 | Webhook URL: `https://<public-host>/api/agent-bridge/webhook/` | ☐ |
| D2 | Format: **Signed JSON** | ☐ |
| D3 | Events: `task.created`, `task.updated` (đúng tên bản CRM) | ☐ |
| D4 | Secret = `BOTTLECRM_WEBHOOK_SECRET` | ☐ |
| D5 | CRM gọi được URL (firewall / HTTPS) | ☐ |
| D6 | Smoke: gán 1 task cho agent user → description có `## Agent result` | ☐ |

Chi tiết hook: xem code `backend/agent_bridge/` và `docs/INSTALL_AGENT.md`, `docs/AGENT_EMPLOYEE.md`.

---

## E. OpenMausBot (bầy bot marketing/sale)

| # | Việc | Xong?
|---|------|------|
| E1 | Cài OpenMausBot (desktop / self-host) | ☐ |
| E2 | Engine: Grok / Claude / model bạn chọn | ☐ |
| E3 | Tạo bot map 1–1 với user CRM (bảng B) | ☐ |
| E4 | Channel `Marketing + CRM` hoặc `Sales` | ☐ |
| E5 | System prompt: CRM là SoT; ghi task/note; không gửi khách khi chưa duyệt | ☐ |

**Map nhanh**

| Bot OpenMausBot | User CRM |
|-----------------|----------|
| Sales Coach | coach-agent@… |
| Researcher | research-agent@… |
| Content | content-agent@… |
| Lifecycle | lifecycle-agent@… |

---

## F. MCP BottleCRM (`bottlecrm-mcp`)

Repo: https://github.com/win95/bottlecrm-mcp

| # | Việc | Xong?
|---|------|------|
| F1 | Clone MCP, `uv sync` | ☐ |
| F2 | `.env`: `BOTTLECRM_URL` + `BOTTLECRM_TOKEN` (PAT) | ☐ |
| F3 | Test: `curl` list leads với Bearer token | ☐ |
| F4 | Đăng ký MCP trong OpenMausBot (`docs/OPENMAUSBOT.md` trong repo MCP) | ☐ |
| F5 | Enable server + cho từng bot quyền MCP `bottlecrm` | ☐ |
| F6 | Chat thử: list opportunities / create task `[COACH] …` | ☐ |

---

## G. Lark (tuỳ chọn R1)

| # | Việc | Xong?
|---|------|------|
| G1 | App Lark Open Platform + quyền bitable / im | ☐ |
| G2 | Base + table Leads / Opportunities | ☐ |
| G3 | Env `LARK_*` + table id | ☐ |
| G4 | Webhook CRM → `/api/lark-bridge/webhook/` | ☐ |
| G5 | Tạo lead test → thấy dòng trên Lark Base | ☐ |

Code: `backend/lark_bridge/`. Docs: `docs/RELEASE_1.md`, `docs/INSTALL.md`.

---

## H. Quy trình vận hành (sau khi xong A–F)

| # | Việc | Xong?
|---|------|------|
| H1 | Việc cho AI = tạo Task + Assign agent user | ☐ |
| H2 | Việc người = assignee người; agent chỉ hỗ trợ | ☐ |
| H3 | Review định kỳ task Completed của agent | ☐ |
| H4 | Tắt agent = deactivate user hoặc revoke PAT | ☐ |
| H5 | Không để `AGENT_EMAILS` trống trên production (tránh match mọi task) | ☐ |

---

## Thứ tự gợi ý (xem dần)

1. **A** (CRM + Celery + migrate)  
2. **B + C** (user agent + PAT + env)  
3. **D** (webhook agent) — 1 task thử  
4. **F** (MCP)  
5. **E** (OpenMausBot map bot)  
6. **G** (Lark) nếu cần  
7. **H** (quy trình team)

---

## Liên kết nhanh trong repo

| Doc | Nội dung |
|-----|----------|
| [SETTINGS_WIRE.md](SETTINGS_WIRE.md) | Gắn app vào Django settings |
| [INSTALL_AGENT.md](INSTALL_AGENT.md) | Cài agent_bridge |
| [AGENT_EMPLOYEE.md](AGENT_EMPLOYEE.md) | Claude employee |
| [RELEASE_1.md](RELEASE_1.md) | Phạm vi Lark R1 |
| [INSTALL.md](INSTALL.md) | Cài đặt bridge |
| [AGENT_ROSTER.md](AGENT_ROSTER.md) | Bảng roster mẫu |

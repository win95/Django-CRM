# Agent roster mẫu — quản lý trên BottleCRM

Mỗi agent = **1 user/profile** trong org. Điền cột khi đã tạo xong.

## Bảng chính

| Role | Email CRM | Profile UUID | OpenMausBot bot name | PAT (có/không, không ghi secret) | Trong AGENT_EMAILS? | Ghi chú |
|------|-----------|--------------|----------------------|----------------------------------|---------------------|--------|
| Coach | coach-agent@ | | Sales Coach | ☐ | ☐ | Nhắc task / deal im |
| Research | research-agent@ | | Researcher | ☐ | ☐ | Note research |
| Content | content-agent@ | | Content | ☐ | ☐ | Brief `[MKT]` |
| Lifecycle | lifecycle-agent@ | | Lifecycle | ☐ | ☐ | Nurture |
| General worker | claude-agent@ | | (optional) | ☐ | ☐ | `agent_bridge` 1 PAT |

## Prefix task

| Prefix | Ai nhận |
|--------|--------|
| `[COACH]` | coach-agent |
| `[RESEARCH]` | research-agent |
| `[MKT]` | content-agent |
| `[LIFE]` | lifecycle-agent |

## Env mẫu (sau khi điền email thật)

```bash
AGENT_EMAILS=coach-agent@yourco.com,research-agent@yourco.com,content-agent@yourco.com,lifecycle-agent@yourco.com,claude-agent@yourco.com
AGENT_PROFILE_IDS=uuid1,uuid2
BOTTLECRM_AGENT_TOKEN=bcrm_pat_…   # thường PAT của claude-agent hoặc research
BOTTLECRM_API_BASE=https://your-crm.example.com
BOTTLECRM_WEBHOOK_SECRET=…
```

## Quy tắc

1. Không admin cho agent user.  
2. Production: luôn set `AGENT_EMAILS` hoặc `AGENT_PROFILE_IDS` (không để trống cả hai nếu code match-all).  
3. Revoke PAT = cắt API/MCP/agent_bridge ngay.  
4. OpenMausBot bot instructions trỏ đúng email CRM tương ứng.

# MoF Media Monitoring

Internal tools for the Egyptian Ministry of Finance media team, in [`mof_monitor/`](mof_monitor/):

- **Media monitor**: collects public news (Egyptian and foreign), YouTube, Telegram, Instagram and Facebook coverage about the Ministry and public finance. It filters for Egypt, scores sentiment and writes a daily bilingual "Citizen Voice" report.
- **MoF Shield (درع المالية)**: finds, scores and tracks websites impersonating the Ministry, and prepares takedown evidence for human review.

See [`mof_monitor/README.md`](mof_monitor/README.md) for setup. Copy `mof_monitor/.env.example` to `mof_monitor/.env` and add your own keys. The `.env` file is never committed.

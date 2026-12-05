# China-first estate — source publication checkpoint

5 December 2026. Source publication is distinct from live deployment, independent runtime acceptance and provider cutover.

| Repository | Merged PR | Exact merge revision |
|---|---|---|
| ORQEVIA | [#529](https://github.com/AndrewLamSingapore/orqevia/pull/529) | `d155565e9efee6f636e84439e30b392d23bccab4` |
| Authority Engine | [#202](https://github.com/AndrewLamSingapore/authority-engine/pull/202) | `4e2743cce9c67cd61ee2d2d4caaa4219a340c273` |
| VELYQUA website | [#34](https://github.com/AndrewLamSingapore/velyqua-website/pull/34) | `5169247473291e22131b8e2c1c3b82b50470257f` |
| THE PORTAL | [#158](https://github.com/AndrewLamSingapore/the-portal/pull/158) | `a19f2ff8c2f76d809167772e90a1f9323c90720a` |
| Living Worlds | [#99](https://github.com/AndrewLamSingapore/living-worlds/pull/99) | `6c26f1ad85280fd01a831b8d67e57f602e175630` |
| Sky Tablet | [#51](https://github.com/AndrewLamSingapore/sky-tablet/pull/51) | `858ad566ef71fd0f36756e883731329e3e346d61` |
| Maxwell | [#16](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/pull/16) | `9191ca9522199be04b88bed533c4ff163b9bc314` |

All seven candidates passed their observed PR workflows. At this checkpoint ORQEVIA, VELYQUA website and Maxwell completed their push workflows successfully; other checks remained in progress. The website's GitHub Pages preview workflow passed, which is not independent production acceptance. Inspect owning repositories for subsequent results.

## Open release gates

- [VELYQUA #146](https://github.com/AndrewLamSingapore/velyqua/pull/146): two source workflows passed, but the required hosting check is failing. Branch protection is retained.
- [Flask #12](https://github.com/AndrewLamSingapore/lam-flask-portfolio/pull/12): candidate CI passed; preserve the submitted coursework and independent deployment until the extension's release boundary is resolved.
- Vercel production cutover is deferred. Existing infrastructure is retained; canceled builds are not production releases.
- Live Chinese provider qualification, approved mirrors and hosting origin, mainland reachability, real backups and restores, physical device/runtime acceptance and accessibility remain separate gates.
- [Dated source recovery inventory](https://github.com/AndrewLamSingapore/authority-engine/blob/4e2743cce9c67cd61ee2d2d4caaa4219a340c273/docs/ECOSYSTEM-SOURCE-LOCK.json) is a historical pin set, not a live deployment manifest.

Own the intelligence. Choose the provider. Verify the result. ORQEVIA is the sole active orchestration identity. Products retain separate source, data and operational authority. No live provider activation, shared runtime or commercial outcome is claimed.

## 中国优先技术生态

本记录确认七项源码合并，不代表全部产品已在中国大陆上线。模型实测、国内代码镜像、独立安装与恢复、生产部署及真实使用效果仍需分别验证。保留历史证据，避免将演示或自动化测试误称为生产验收。

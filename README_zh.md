# unitree-go2-edu-sdk2-ros2-preflight-checker

**零依赖 Python 3.9+ 宇树 `Go2 EDU` / `G1 EDU` 二开前置核验 CLI：版本权限边界、`ROS 2 CycloneDDS` 网卡与 MTU、`Unitree L1` / `Livox Mid-360` 雷达子网、以及二手 48 项实验室交付检查。**

[English README](README.md) · [中英对照检查矩阵](https://guma-robots.github.io/unitree-go2-edu-sdk2-ros2-preflight-checker/) · [GitHub Pages 文档](docs/SDK2_ROS2_PREFLIGHT_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) · [机复宝二手 48 项验机](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)

---

## 高校与集成商最常踩的 4 类二开前置坑

1. **误买 `Go2 Air` 或 `Go2 Pro` 当成 `Go2 EDU` 做底层控制**：`Air` / `Standard` 无法直接 SSH 登录 `Orin NX` 并开放底层 `rt/lowcmd` SDK2 控制；`Pro` 仅支持高层应用与有限接口，未配 `EDU` 扩展算力板前无法做板载底层力控研发。
2. **`CycloneDDS` 网卡、MTU 与 `ROS_DOMAIN_ID` 错配**：未设置 `CYCLONEDDS_URI`、绑定了 `lo` 回环网卡、网卡 `MTU < 1500` 导致点云分片丢包、或同网段多台机器共用 `ROS_DOMAIN_ID=0` 串台。
3. **网口雷达子网与时间同步缺失**：`Livox Mid-360` / `Unitree L1` 网口 IP 与主机网卡别名不在同一 `/24` 子网、或缺少 `PTP` / `chrony` 对时导致 SLAM 建图漂移。
4. **二手实验室整机交付缺项**：未核验 48 项电机/减速器/电池检测报告、未交付 `Orin NX` SSH 凭证、未实测遥控急停阻尼，或电池 `SOH < 70%`。

本工具仅依赖 Python 3.9+ 标准库，在离线环境下按 JSON 清单一次性核验上述全部门禁。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-go2-edu-sdk2-ros2-preflight-checker.git
cd unitree-go2-edu-sdk2-ros2-preflight-checker

# 运行自带 Go2 EDU + Mid-360 演示样例
PYTHONPATH=src python3 -m unitree_sdk2_preflight.cli demo

# 审计通过样例与拒收样例
PYTHONPATH=src python3 -m unitree_sdk2_preflight.cli audit examples/go2_edu_mid360_pass.json --json
PYTHONPATH=src python3 -m unitree_sdk2_preflight.cli audit examples/go2_air_cyclonedds_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 整机交付与 48 项验机支持

- **鼓马机器人（GUMA Robots）全新 EDU 交付与工坊演示**：[Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)
- **机复宝（JiFuBao）48 项验机二手科研宇树整机**：[robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-go2-edu-sdk2-ros2-preflight-checker)
- **联系渠道**：`hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

开源协议：`MIT`

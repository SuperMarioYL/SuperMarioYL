"""Current profile copy shared by the selected hero and the README section figures."""

# Media order follows UCM's Prefix Cache guide. L1–L4 are explanatory labels for
# this profile, not UCM enum values or a mandatory four-hop transfer pipeline.
UCM_PREFIX_CACHE = "https://ucm.readthedocs.io/en/latest/user-guide/prefix-cache/index.html"
KV_TIERS = (
    ("L1", "HBM", "HBM"),
    ("L2", "DRAM", "DRAM"),
    ("L3", "Local SSD", "本地 SSD"),
    ("L4", "Remote storage", "远端存储"),
)
INFERENCE_DETAIL = {
    "en": "KV Cache · L1–L4",
    "cn": "KV Cache · L1–L4 分层",
}
AGENT_DETAIL = {"en": "Agent Loop · RSI · MCP", "cn": "Agent Loop · RSI · MCP"}
CLOUD_DETAIL = {"en": "Kubernetes · P/D deployment", "cn": "Kubernetes · PD 分离部署"}
COPY = {
    "en": {
        "intro": "I work across AI agents, cloud-native AI and inference acceleration: Agent Loop / RSI, disaggregated P/D deployments, and tiered KV cache reuse.",
        "outro": "The agent layer uses model services; the inference layer connects engines to tiered storage for KV cache reuse; the cloud-native layer provides routing, P/D deployment and compute resources.",
        "footer": "Happy to talk tech and build together.",
    },
    "cn": {
        "intro": "我同时在 AI 智能体、云原生 AI 和推理加速三个方向做研究与工程实践，关注 Agent Loop / RSI、PD 分离部署，以及 KV Cache 分层复用。",
        "outro": "智能体层通过推理服务调用模型，推理层通过 KV Connector 卸载与复用 KV Cache；云原生层负责入口路由、P/D 工作负载和计算资源。",
        "footer": "欢迎交流技术，也欢迎一起做项目。",
    },
}
TITLES = {
    "en": {"atlas": "System architecture", "capabilities": "Capabilities", "stack": "Tech stack", "journey": "Parallel tracks", "footer": "Get in touch"},
    "cn": {"atlas": "系统架构", "capabilities": "核心能力", "stack": "技术栈", "journey": "并行探索", "footer": "欢迎交流"},
}
CAPABILITY_DESCRIPTION = {
    "en": "Agent Loop and RSI, disaggregated Prefill/Decode deployment, and vLLM Connector offload with tiered KV storage.",
    "cn": "Agent Loop 与 RSI、Prefill/Decode 分离部署，以及通过 vLLM Connector 和分层 KV 存储实现的卸载与复用。",
}
TECH_STACK = {
    "en": [
        ("AI Agent", "agent", ["Agent Loop", "RSI", "Skills", "MCP", "LlamaIndex", "Milvus"]),
        ("Cloud Native AI", "cloud", ["Kubernetes", "Volcano", "Kubeflow", "KubeRay/Ray", "KEDA", "KServe", "P/D Disaggregation"]),
        ("Inference", "cache", ["vLLM", "SGLang", "KV Connector", "prefix caching", "KV Offload", "L1–L4 Cache", "KV-cache", "PagedAttention", "continuous batching", "speculative decoding", "FlashAttention", "chunked prefill", "FP8/AWQ quantization", "TP/PP parallelism", "LoRA serving"]),
    ],
    "cn": [
        ("AI 智能体", "agent", ["Agent Loop", "RSI", "Skills", "MCP", "LlamaIndex", "Milvus"]),
        ("云原生 AI", "cloud", ["Kubernetes", "Volcano", "Kubeflow", "KubeRay/Ray", "KEDA", "KServe", "PD 分离部署"]),
        ("推理加速", "cache", ["vLLM", "SGLang", "KV Connector", "prefix caching", "KV Offload", "L1–L4 分层缓存", "KV-cache", "PagedAttention", "continuous batching", "speculative decoding", "FlashAttention", "chunked prefill", "量化 FP8/AWQ", "TP/PP 并行", "LoRA serving"]),
    ],
}

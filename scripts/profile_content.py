"""Current profile copy shared by the selected hero and the README section figures."""

# Media order follows UCM's Prefix Cache guide. L1–L4 are explanatory labels for
# this profile, not UCM enum values or a mandatory four-hop transfer pipeline.
KV_TIERS = (
    ("L1", "HBM", "HBM"),
    ("L2", "DRAM", "DRAM"),
    ("L3", "Local SSD", "本地 SSD"),
    ("L4", "Remote storage", "远端存储"),
)
TITLES = {
    "en": {
        "atlas": "System architecture",
        "capabilities": "Capabilities",
        "stack": "Tech stack",
        "journey": "Parallel tracks",
        "footer": "Get in touch",
    },
    "cn": {
        "atlas": "系统架构",
        "capabilities": "核心能力",
        "stack": "技术栈",
        "journey": "并行探索",
        "footer": "欢迎交流",
    },
}
TECH_STACK = {
    "en": [
        ("AI Agent", ["Agent Loop", "RSI", "Skills", "MCP", "LlamaIndex", "Milvus"]),
        (
            "Cloud Native AI",
            ["Kubernetes", "Volcano", "Kubeflow", "KubeRay/Ray", "KEDA", "KServe", "P/D Disaggregation"],
        ),
        (
            "Inference",
            [
                "vLLM",
                "SGLang",
                "KV Connector",
                "prefix caching",
                "KV Offload",
                "L1–L4 Cache",
                "KV-cache",
                "PagedAttention",
                "continuous batching",
                "speculative decoding",
                "FlashAttention",
                "chunked prefill",
                "FP8/AWQ quantization",
                "TP/PP parallelism",
                "LoRA serving",
            ],
        ),
    ],
    "cn": [
        ("AI 智能体", ["Agent Loop", "RSI", "Skills", "MCP", "LlamaIndex", "Milvus"]),
        (
            "云原生 AI",
            ["Kubernetes", "Volcano", "Kubeflow", "KubeRay/Ray", "KEDA", "KServe", "PD 分离部署"],
        ),
        (
            "推理加速",
            [
                "vLLM",
                "SGLang",
                "KV Connector",
                "prefix caching",
                "KV Offload",
                "L1–L4 分层缓存",
                "KV-cache",
                "PagedAttention",
                "continuous batching",
                "speculative decoding",
                "FlashAttention",
                "chunked prefill",
                "量化 FP8/AWQ",
                "TP/PP 并行",
                "LoRA serving",
            ],
        ),
    ],
}

AGENT, CLOUD, CACHE = range(3)


class Profile:
    """Keep the role order and bilingual module labels shared across the profile diagrams."""

    def __init__(self, lang):
        self.lang = lang
        cn = lang == "cn"
        self.labels = (
            ("AI 智能体", "应用层") if cn else ("AI Agent", "APPLICATION"),
            ("云原生 AI", "基础设施层") if cn else ("Cloud Native AI", "INFRASTRUCTURE"),
            ("推理加速", "推理层") if cn else ("Inference acceleration", "MODEL SERVING"),
        )
        self.details = (
            "Agent Loop · RSI · MCP",
            "Kubernetes · PD 分离部署" if cn else "Kubernetes · P/D deployment",
            "KV Cache · L1–L4 分层" if cn else "KV Cache · L1–L4",
        )
        self.focus = (
            "编排与自我改进" if cn else "Orchestration & self-improvement",
            "分离部署与资源调度" if cn else "P/D deployment & scheduling",
            "分层卸载与缓存复用" if cn else "KV offload & cache reuse",
        )
        self.capabilities = (
            (
                "Agent Loop · RSI",
                "任务内循环，经验驱动策略改进。" if cn else "Task loops. Experience-driven improvement.",
            ),
            (
                "Prefill / Decode",
                "分离预填充与解码，按需扩缩容。" if cn else "Separate prefill and decode. Scale each pool.",
            ),
            (
                "vLLM KV Connector",
                "卸载与加载 KV，复用已有计算。" if cn else "Offload and reload KV. Reuse past computation.",
            ),
        )
        self.cells = (
            (
                (
                    "智能体运行" if cn else "Agent runtime",
                    "Agent Loop · Multi-agent",
                    "规划 · 护栏 · 反思" if cn else "Planning · Guardrails · Reflection",
                ),
                ("工具与上下文" if cn else "Tools & context", "MCP · Skills", "Memory · RAG · GraphRAG"),
                (
                    "评测与自改进" if cn else "Evaluation & improvement",
                    "Eval · Observability",
                    "RSI · 策略 / Skills" if cn else "RSI · Policies / Skills",
                ),
            ),
            (
                (
                    "入口与路由" if cn else "Gateway & routing",
                    "Gateway · Router",
                    "多租户服务" if cn else "Multi-tenant serving",
                ),
                (
                    "PD 工作负载" if cn else "P/D workloads",
                    "Prefill pool · Decode pool",
                    "独立部署与扩缩容" if cn else "Independent deployment & scale",
                ),
                (
                    "计算与存储" if cn else "Compute & storage",
                    "Kubernetes · GPU scheduling",
                    "Storage · Networking",
                ),
            ),
            (
                ("推理引擎" if cn else "Inference engines", "vLLM / SGLang", "Scheduler · Model execution"),
                (
                    "KV 接入" if cn else "KV integration",
                    "vLLM KV Connector",
                    "命中查询 · 加载 · 卸载" if cn else "Lookup · Load · Offload",
                ),
                (
                    "分层缓存" if cn else "Tiered KV cache",
                    "Prefix Cache · KV Offload",
                    "HBM · DRAM · SSD · Remote",
                ),
            ),
        )

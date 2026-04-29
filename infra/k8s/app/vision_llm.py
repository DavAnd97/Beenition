from cdk8s import Size, Chart
from cdk8s_plus_28 import (
    Deployment,
    ContainerProps,
    Service,
    ServicePort,
    ServiceType,
    Ingress,
    IngressBackend,
    ContainerResources,
    CpuResources,
    Cpu,
    MemoryResources,
    ContainerSecurityContextProps,
)

from infra.k8s.util.image import get_image_by_tag


class VisionLLM:
    def __init__(self, chart: Chart):
        deploy = Deployment(
            chart,
            "vision-llm-deployment",
            replicas=1,
            containers=[
                ContainerProps(
                    name="vision-llm",
                    image=get_image_by_tag("vision-llm"),
                    port=11434,
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100)),
                        memory=MemoryResources(request=Size.mebibytes(128)),
                    ),
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                ),
            ],
        )
        self.service = Service(
            chart,
            "vision-llm--service",
            type=ServiceType.CLUSTER_IP,
            ports=[ServicePort(port=11434, target_port=11434)],
            selector=deploy.to_pod_selector(),
        )

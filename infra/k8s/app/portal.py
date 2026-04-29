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


class Portal:
    def __init__(self, environment_ingress: Ingress, chart: Chart):
        deploy = Deployment(
            chart,
            "portal-deployment",
            replicas=1,
            containers=[
                ContainerProps(
                    name="portal",
                    image=get_image_by_tag("portal"),
                    port=3000,
                    resources=ContainerResources(
                        cpu=CpuResources(limit=Cpu.millis(100), request=Cpu.millis(100)),
                        memory=MemoryResources(
                            limit=Size.mebibytes(128), request=Size.mebibytes(128)
                        ),
                    ),
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                ),
            ],
        )
        service = Service(
            chart,
            "portal-service",
            type=ServiceType.CLUSTER_IP,
            ports=[ServicePort(port=3000, target_port=3000)],
            selector=deploy.to_pod_selector(),
        )

        service.metadata.add_annotation("cloud.google.com/neg", '{"ingress": true}')

        environment_ingress.add_host_default_backend(
            "beenition.com", IngressBackend.from_service(service)
        )
        environment_ingress.add_default_backend(IngressBackend.from_service(service))

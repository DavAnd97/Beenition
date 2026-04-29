from google.cloud import artifactregistry_v1


def get_image_by_tag(
    package: str,
    project_id: str = "beenition",
    region: str = "europe-west1",
    repository: str = "beenition",
    tag: str = "latest",
) -> str:
    client = artifactregistry_v1.ArtifactRegistryClient()

    # Format the parent repository path
    name = f"projects/{project_id}/locations/{region}/repositories/{repository}/packages/{package}/tags/{tag}"

    # List docker images in the repository
    request = artifactregistry_v1.GetTagRequest(name=name)
    response = client.get_tag(request=request)

    if response is None:
        raise Exception(f"Image not found: {name}")

    # Return the image digest
    return f"{region}-docker.pkg.dev/{project_id}/{repository}/{package}@{response.version.split("/")[-1]}"

gcloud projects add-iam-policy-binding projects/beenition \
    --role=roles/iam.serviceAccountTokenCreator \
    --member=principal://iam.googleapis.com/projects/793981634628/locations/global/workloadIdentityPools/beenition.svc.id.goog/subject/ns/main-prod/sa/api-service-account \
    --condition=None



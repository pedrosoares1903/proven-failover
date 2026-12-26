# Usage: source env.sh
export TF_VAR_subscription_id=$(az account show --query id -o tsv)
export TF_VAR_github_repo_id=$(gh api repos/pedrosoares1903/proven-failover --jq .id)
echo "subscription: ${TF_VAR_subscription_id:0:8}...  repository: $TF_VAR_github_repo_id"

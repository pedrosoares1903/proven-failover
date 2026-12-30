# Usage: source env.sh [hours]    the session lasts 4 hours by default
export TF_VAR_subscription_id=$(az account show --query id -o tsv)
export TF_VAR_expires_at=$(date -u -d "+${1:-4} hours" +%Y-%m-%dT%H:%M:%SZ)
echo "subscription: ${TF_VAR_subscription_id:0:8}...  expires at: $TF_VAR_expires_at"

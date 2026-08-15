# """
# ToolR Demo — 100+ MCP Tools Test
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

# This script registers 100+ realistic MCP tools across multiple domains
# (Kubernetes, Kafka, Jira, GitHub, Database, Monitoring, CI/CD, etc.)
# and demonstrates how ToolR selects only the 2-5 most relevant tools
# for any given query.

# Usage:
#     python demo_100_tools.py
# """

# import asyncio
# import time

# from toolr import ToolRouter, ToolRConfig, ToolMetadata


# # ═══════════════════════════════════════════════════════════════
# # 100+ REALISTIC MCP TOOLS
# # ═══════════════════════════════════════════════════════════════

# KUBERNETES_TOOLS = [
#     ToolMetadata(name="k8s_get_pods", server="kubernetes-mcp", description="List all pods in a namespace", domain="kubernetes", resource="pod", operation="read", intents=["list", "find"], entities=["pod", "namespace"]),
#     ToolMetadata(name="k8s_get_pod", server="kubernetes-mcp", description="Get a specific pod by name", domain="kubernetes", resource="pod", operation="read", intents=["find", "describe"], entities=["pod"]),
#     ToolMetadata(name="k8s_get_pod_logs", server="kubernetes-mcp", description="Get logs from a pod", domain="kubernetes", resource="pod", operation="read", intents=["list", "find"], entities=["pod", "log"]),
#     ToolMetadata(name="k8s_get_pod_status", server="kubernetes-mcp", description="Get the status and health of a pod", domain="kubernetes", resource="pod", operation="read", intents=["describe", "find"], entities=["pod"]),
#     ToolMetadata(name="k8s_delete_pod", server="kubernetes-mcp", description="Delete a pod by name", domain="kubernetes", resource="pod", operation="delete", intents=["delete", "remove"], entities=["pod"], risk="medium"),
#     ToolMetadata(name="k8s_restart_pod", server="kubernetes-mcp", description="Restart a pod by deleting and recreating it", domain="kubernetes", resource="pod", operation="admin", intents=["restart"], entities=["pod"], risk="medium"),
#     ToolMetadata(name="k8s_get_deployments", server="kubernetes-mcp", description="List all deployments in a namespace", domain="kubernetes", resource="deployment", operation="read", intents=["list", "find"], entities=["deployment", "namespace"]),
#     ToolMetadata(name="k8s_get_deployment", server="kubernetes-mcp", description="Get details of a specific deployment", domain="kubernetes", resource="deployment", operation="read", intents=["find", "describe"], entities=["deployment"]),
#     ToolMetadata(name="k8s_scale_deployment", server="kubernetes-mcp", description="Scale a deployment to a specific number of replicas", domain="kubernetes", resource="deployment", operation="admin", intents=["scale"], entities=["deployment"], risk="medium", input_schema={"type": "object", "properties": {"name": {"type": "string"}, "replicas": {"type": "integer"}}}),
#     ToolMetadata(name="k8s_rollback_deployment", server="kubernetes-mcp", description="Rollback a deployment to the previous revision", domain="kubernetes", resource="deployment", operation="admin", intents=["rollback"], entities=["deployment"], risk="high"),
#     ToolMetadata(name="k8s_get_services", server="kubernetes-mcp", description="List all services in a namespace", domain="kubernetes", resource="service", operation="read", intents=["list", "find"], entities=["service", "namespace"]),
#     ToolMetadata(name="k8s_get_service", server="kubernetes-mcp", description="Get details of a specific service", domain="kubernetes", resource="service", operation="read", intents=["find", "describe"], entities=["service"]),
#     ToolMetadata(name="k8s_restart_service", server="kubernetes-mcp", description="Restart a Kubernetes service by rolling its deployment", domain="kubernetes", resource="service", operation="admin", intents=["restart"], entities=["service"], risk="medium"),
#     ToolMetadata(name="k8s_get_namespaces", server="kubernetes-mcp", description="List all Kubernetes namespaces", domain="kubernetes", resource="namespace", operation="read", intents=["list"], entities=["namespace"]),
#     ToolMetadata(name="k8s_create_namespace", server="kubernetes-mcp", description="Create a new Kubernetes namespace", domain="kubernetes", resource="namespace", operation="write", intents=["create"], entities=["namespace"]),
#     ToolMetadata(name="k8s_get_nodes", server="kubernetes-mcp", description="List all cluster nodes", domain="kubernetes", resource="node", operation="read", intents=["list", "find"], entities=["node"]),
#     ToolMetadata(name="k8s_get_node_status", server="kubernetes-mcp", description="Get health status of a cluster node", domain="kubernetes", resource="node", operation="read", intents=["describe", "find"], entities=["node"]),
#     ToolMetadata(name="k8s_get_events", server="kubernetes-mcp", description="Get Kubernetes events for a namespace", domain="kubernetes", resource="event", operation="read", intents=["list", "find"], entities=["event", "namespace"]),
#     ToolMetadata(name="k8s_get_configmaps", server="kubernetes-mcp", description="List ConfigMaps in a namespace", domain="kubernetes", resource="config", operation="read", intents=["list"], entities=["config", "namespace"]),
#     ToolMetadata(name="k8s_get_secrets", server="kubernetes-mcp", description="List secrets in a namespace", domain="kubernetes", resource="secret", operation="read", intents=["list"], entities=["secret", "namespace"], permissions=["secret.read"]),
#     ToolMetadata(name="k8s_get_ingresses", server="kubernetes-mcp", description="List all ingress resources", domain="kubernetes", resource="ingress", operation="read", intents=["list", "find"], entities=["ingress"]),
#     ToolMetadata(name="k8s_apply_manifest", server="kubernetes-mcp", description="Apply a YAML manifest to the cluster", domain="kubernetes", resource="manifest", operation="write", intents=["create", "update"], entities=["manifest"], risk="high"),
#     ToolMetadata(name="k8s_get_hpa", server="kubernetes-mcp", description="Get horizontal pod autoscaler details", domain="kubernetes", resource="hpa", operation="read", intents=["find", "describe"], entities=["hpa", "deployment"]),
# ]

# KAFKA_TOOLS = [
#     ToolMetadata(name="kafka_get_topics", server="kafka-mcp", description="List all Kafka topics", domain="kafka", resource="topic", operation="read", intents=["list", "find"], entities=["topic", "kafka"]),
#     ToolMetadata(name="kafka_get_topic", server="kafka-mcp", description="Get details of a specific Kafka topic", domain="kafka", resource="topic", operation="read", intents=["find", "describe"], entities=["topic", "kafka"]),
#     ToolMetadata(name="kafka_create_topic", server="kafka-mcp", description="Create a new Kafka topic", domain="kafka", resource="topic", operation="write", intents=["create"], entities=["topic", "kafka"], input_schema={"type": "object", "properties": {"name": {"type": "string"}, "partitions": {"type": "integer"}, "replication_factor": {"type": "integer"}}}),
#     ToolMetadata(name="kafka_delete_topic", server="kafka-mcp", description="Delete a Kafka topic permanently", domain="kafka", resource="topic", operation="delete", intents=["delete", "remove"], entities=["topic", "kafka"], risk="high"),
#     ToolMetadata(name="kafka_get_topic_config", server="kafka-mcp", description="Get configuration of a Kafka topic", domain="kafka", resource="topic", operation="read", intents=["find", "describe"], entities=["topic", "config", "kafka"]),
#     ToolMetadata(name="kafka_update_topic_config", server="kafka-mcp", description="Update Kafka topic configuration", domain="kafka", resource="topic", operation="update", intents=["update", "modify"], entities=["topic", "config", "kafka"]),
#     ToolMetadata(name="kafka_get_consumer_groups", server="kafka-mcp", description="List all Kafka consumer groups", domain="kafka", resource="consumer", operation="read", intents=["list", "find"], entities=["consumer", "kafka"]),
#     ToolMetadata(name="kafka_get_consumer_group", server="kafka-mcp", description="Get details of a specific consumer group", domain="kafka", resource="consumer", operation="read", intents=["find", "describe"], entities=["consumer", "kafka"]),
#     ToolMetadata(name="kafka_get_consumer_lag", server="kafka-mcp", description="Get consumer group lag for all topics", domain="kafka", resource="consumer", operation="read", intents=["find", "count"], entities=["consumer", "kafka"], relationships=["consumer_reads_topic"]),
#     ToolMetadata(name="kafka_get_consumer_status", server="kafka-mcp", description="Get health status of a consumer group", domain="kafka", resource="consumer", operation="read", intents=["find", "describe"], entities=["consumer", "kafka"]),
#     ToolMetadata(name="kafka_reset_consumer_offset", server="kafka-mcp", description="Reset consumer group offset to earliest or latest", domain="kafka", resource="consumer", operation="admin", intents=["update"], entities=["consumer", "kafka"], risk="high"),
#     ToolMetadata(name="kafka_get_brokers", server="kafka-mcp", description="List all Kafka brokers in the cluster", domain="kafka", resource="broker", operation="read", intents=["list", "find"], entities=["broker", "kafka"]),
#     ToolMetadata(name="kafka_get_broker_config", server="kafka-mcp", description="Get configuration of a Kafka broker", domain="kafka", resource="broker", operation="read", intents=["find", "describe"], entities=["broker", "config", "kafka"]),
#     ToolMetadata(name="kafka_produce_message", server="kafka-mcp", description="Produce a message to a Kafka topic", domain="kafka", resource="message", operation="write", intents=["create"], entities=["message", "topic", "kafka"]),
#     ToolMetadata(name="kafka_consume_messages", server="kafka-mcp", description="Consume messages from a Kafka topic", domain="kafka", resource="message", operation="read", intents=["list", "find"], entities=["message", "topic", "kafka"]),
# ]

# JIRA_TOOLS = [
#     ToolMetadata(name="jira_get_issues", server="jira-mcp", description="Search and list Jira issues with JQL", domain="jira", resource="ticket", operation="read", intents=["list", "find", "search"], entities=["ticket"]),
#     ToolMetadata(name="jira_get_issue", server="jira-mcp", description="Get details of a specific Jira issue", domain="jira", resource="ticket", operation="read", intents=["find", "describe"], entities=["ticket"]),
#     ToolMetadata(name="jira_create_issue", server="jira-mcp", description="Create a new Jira issue", domain="jira", resource="ticket", operation="write", intents=["create"], entities=["ticket"], input_schema={"type": "object", "properties": {"summary": {"type": "string"}, "description": {"type": "string"}, "project": {"type": "string"}, "issue_type": {"type": "string"}}}),
#     ToolMetadata(name="jira_update_issue", server="jira-mcp", description="Update an existing Jira issue", domain="jira", resource="ticket", operation="update", intents=["update", "modify"], entities=["ticket"]),
#     ToolMetadata(name="jira_delete_issue", server="jira-mcp", description="Delete a Jira issue", domain="jira", resource="ticket", operation="delete", intents=["delete", "remove"], entities=["ticket"], risk="medium"),
#     ToolMetadata(name="jira_add_comment", server="jira-mcp", description="Add a comment to a Jira issue", domain="jira", resource="ticket", operation="write", intents=["create", "add"], entities=["ticket", "comment"]),
#     ToolMetadata(name="jira_assign_issue", server="jira-mcp", description="Assign a Jira issue to a user", domain="jira", resource="ticket", operation="update", intents=["update"], entities=["ticket", "user"]),
#     ToolMetadata(name="jira_transition_issue", server="jira-mcp", description="Transition a Jira issue to a different status", domain="jira", resource="ticket", operation="update", intents=["update"], entities=["ticket"]),
#     ToolMetadata(name="jira_get_projects", server="jira-mcp", description="List all Jira projects", domain="jira", resource="project", operation="read", intents=["list"], entities=["project"]),
#     ToolMetadata(name="jira_get_sprints", server="jira-mcp", description="List sprints for a Jira board", domain="jira", resource="sprint", operation="read", intents=["list", "find"], entities=["sprint"]),
# ]

# GITHUB_TOOLS = [
#     ToolMetadata(name="github_get_repos", server="github-mcp", description="List repositories for a user or organization", domain="github", resource="repository", operation="read", intents=["list", "find"], entities=["repository"]),
#     ToolMetadata(name="github_get_repo", server="github-mcp", description="Get details of a specific repository", domain="github", resource="repository", operation="read", intents=["find", "describe"], entities=["repository"]),
#     ToolMetadata(name="github_create_repo", server="github-mcp", description="Create a new GitHub repository", domain="github", resource="repository", operation="write", intents=["create"], entities=["repository"]),
#     ToolMetadata(name="github_get_pull_requests", server="github-mcp", description="List pull requests for a repository", domain="github", resource="pr", operation="read", intents=["list", "find"], entities=["pr", "repository"]),
#     ToolMetadata(name="github_get_pull_request", server="github-mcp", description="Get details of a specific pull request", domain="github", resource="pr", operation="read", intents=["find", "describe"], entities=["pr"]),
#     ToolMetadata(name="github_create_pull_request", server="github-mcp", description="Create a new pull request", domain="github", resource="pr", operation="write", intents=["create"], entities=["pr", "repository"]),
#     ToolMetadata(name="github_merge_pull_request", server="github-mcp", description="Merge a pull request", domain="github", resource="pr", operation="admin", intents=["merge"], entities=["pr"], risk="medium"),
#     ToolMetadata(name="github_get_issues", server="github-mcp", description="List GitHub issues for a repository", domain="github", resource="issue", operation="read", intents=["list", "find"], entities=["issue", "repository"]),
#     ToolMetadata(name="github_create_issue", server="github-mcp", description="Create a new GitHub issue", domain="github", resource="issue", operation="write", intents=["create"], entities=["issue", "repository"]),
#     ToolMetadata(name="github_get_branches", server="github-mcp", description="List branches of a repository", domain="github", resource="branch", operation="read", intents=["list", "find"], entities=["branch", "repository"]),
#     ToolMetadata(name="github_create_branch", server="github-mcp", description="Create a new branch in a repository", domain="github", resource="branch", operation="write", intents=["create"], entities=["branch", "repository"]),
#     ToolMetadata(name="github_get_commits", server="github-mcp", description="List commits on a branch", domain="github", resource="commit", operation="read", intents=["list", "find"], entities=["commit", "branch"]),
#     ToolMetadata(name="github_get_actions_runs", server="github-mcp", description="List GitHub Actions workflow runs", domain="github", resource="pipeline", operation="read", intents=["list", "find"], entities=["pipeline", "repository"]),
#     ToolMetadata(name="github_trigger_action", server="github-mcp", description="Trigger a GitHub Actions workflow", domain="github", resource="pipeline", operation="admin", intents=["start"], entities=["pipeline", "repository"]),
#     ToolMetadata(name="github_get_releases", server="github-mcp", description="List releases of a repository", domain="github", resource="release", operation="read", intents=["list", "find"], entities=["release", "repository"]),
# ]

# DATABASE_TOOLS = [
#     ToolMetadata(name="db_list_databases", server="database-mcp", description="List all databases on the server", domain="database", resource="database", operation="read", intents=["list"], entities=["database"]),
#     ToolMetadata(name="db_list_tables", server="database-mcp", description="List all tables in a database", domain="database", resource="table", operation="read", intents=["list"], entities=["table", "database"]),
#     ToolMetadata(name="db_describe_table", server="database-mcp", description="Get schema and column details of a table", domain="database", resource="table", operation="read", intents=["describe"], entities=["table"]),
#     ToolMetadata(name="db_run_query", server="database-mcp", description="Execute a read-only SQL query", domain="database", resource="query", operation="read", intents=["find", "search"], entities=["query", "database"]),
#     ToolMetadata(name="db_get_slow_queries", server="database-mcp", description="List currently running slow queries", domain="database", resource="query", operation="read", intents=["find", "list"], entities=["query", "database"]),
#     ToolMetadata(name="db_get_connections", server="database-mcp", description="Show active database connections", domain="database", resource="connection", operation="read", intents=["list", "count"], entities=["connection", "database"]),
#     ToolMetadata(name="db_kill_query", server="database-mcp", description="Kill a running database query", domain="database", resource="query", operation="admin", intents=["stop", "delete"], entities=["query"], risk="medium"),
#     ToolMetadata(name="db_get_replication_status", server="database-mcp", description="Check database replication lag and status", domain="database", resource="replication", operation="read", intents=["find", "describe"], entities=["replication", "database"]),
#     ToolMetadata(name="db_create_backup", server="database-mcp", description="Create a database backup", domain="database", resource="backup", operation="write", intents=["create"], entities=["backup", "database"]),
#     ToolMetadata(name="db_restore_backup", server="database-mcp", description="Restore a database from backup", domain="database", resource="backup", operation="admin", intents=["restore"], entities=["backup", "database"], risk="high"),
# ]

# MONITORING_TOOLS = [
#     ToolMetadata(name="monitor_get_alerts", server="monitoring-mcp", description="List active alerts and incidents", domain="monitoring", resource="alert", operation="read", intents=["list", "find"], entities=["alert"]),
#     ToolMetadata(name="monitor_get_alert", server="monitoring-mcp", description="Get details of a specific alert", domain="monitoring", resource="alert", operation="read", intents=["find", "describe"], entities=["alert"]),
#     ToolMetadata(name="monitor_acknowledge_alert", server="monitoring-mcp", description="Acknowledge an active alert", domain="monitoring", resource="alert", operation="update", intents=["update"], entities=["alert"]),
#     ToolMetadata(name="monitor_silence_alert", server="monitoring-mcp", description="Silence an alert for a specified duration", domain="monitoring", resource="alert", operation="update", intents=["update", "stop"], entities=["alert"]),
#     ToolMetadata(name="monitor_get_metrics", server="monitoring-mcp", description="Query metrics from Prometheus/Grafana", domain="monitoring", resource="metric", operation="read", intents=["find", "search"], entities=["metric"]),
#     ToolMetadata(name="monitor_get_dashboards", server="monitoring-mcp", description="List monitoring dashboards", domain="monitoring", resource="dashboard", operation="read", intents=["list", "find"], entities=["dashboard"]),
#     ToolMetadata(name="monitor_get_service_health", server="monitoring-mcp", description="Get health status of a monitored service", domain="monitoring", resource="service", operation="read", intents=["find", "describe"], entities=["service", "health"]),
#     ToolMetadata(name="monitor_get_uptime", server="monitoring-mcp", description="Get uptime statistics for a service", domain="monitoring", resource="service", operation="read", intents=["find", "count"], entities=["service", "uptime"]),
#     ToolMetadata(name="monitor_create_alert_rule", server="monitoring-mcp", description="Create a new alerting rule", domain="monitoring", resource="alert", operation="write", intents=["create"], entities=["alert", "rule"]),
#     ToolMetadata(name="monitor_get_logs", server="monitoring-mcp", description="Search and query application logs", domain="monitoring", resource="log", operation="read", intents=["find", "search"], entities=["log"]),
# ]

# CICD_TOOLS = [
#     ToolMetadata(name="cicd_get_pipelines", server="cicd-mcp", description="List all CI/CD pipelines", domain="cicd", resource="pipeline", operation="read", intents=["list", "find"], entities=["pipeline"]),
#     ToolMetadata(name="cicd_get_pipeline", server="cicd-mcp", description="Get details of a specific pipeline", domain="cicd", resource="pipeline", operation="read", intents=["find", "describe"], entities=["pipeline"]),
#     ToolMetadata(name="cicd_trigger_pipeline", server="cicd-mcp", description="Trigger a CI/CD pipeline run", domain="cicd", resource="pipeline", operation="admin", intents=["start"], entities=["pipeline"]),
#     ToolMetadata(name="cicd_cancel_pipeline", server="cicd-mcp", description="Cancel a running pipeline", domain="cicd", resource="pipeline", operation="admin", intents=["stop"], entities=["pipeline"]),
#     ToolMetadata(name="cicd_get_build_logs", server="cicd-mcp", description="Get build logs for a pipeline run", domain="cicd", resource="pipeline", operation="read", intents=["find", "list"], entities=["pipeline", "log"]),
#     ToolMetadata(name="cicd_deploy_to_staging", server="cicd-mcp", description="Deploy an artifact to the staging environment", domain="cicd", resource="deployment", operation="admin", intents=["deploy"], entities=["deployment"], risk="medium"),
#     ToolMetadata(name="cicd_deploy_to_production", server="cicd-mcp", description="Deploy an artifact to the production environment", domain="cicd", resource="deployment", operation="admin", intents=["deploy"], entities=["deployment"], risk="high"),
#     ToolMetadata(name="cicd_rollback_deployment", server="cicd-mcp", description="Rollback a deployment to a previous version", domain="cicd", resource="deployment", operation="admin", intents=["rollback"], entities=["deployment"], risk="high"),
#     ToolMetadata(name="cicd_get_artifacts", server="cicd-mcp", description="List build artifacts for a pipeline", domain="cicd", resource="artifact", operation="read", intents=["list", "find"], entities=["artifact", "pipeline"]),
#     ToolMetadata(name="cicd_get_test_results", server="cicd-mcp", description="Get test results for a pipeline run", domain="cicd", resource="test", operation="read", intents=["find", "list"], entities=["test", "pipeline"]),
# ]

# JOBS_TOOLS = [
#     ToolMetadata(name="jobs_get_jobs", server="jobs-mcp", description="List all jobs", domain="jobs", resource="job", operation="read", intents=["list", "find", "count"], entities=["job"]),
#     ToolMetadata(name="jobs_get_job", server="jobs-mcp", description="Get details of a specific job", domain="jobs", resource="job", operation="read", intents=["find", "describe"], entities=["job"]),
#     ToolMetadata(name="jobs_create_job", server="jobs-mcp", description="Create a new job", domain="jobs", resource="job", operation="write", intents=["create"], entities=["job"]),
#     ToolMetadata(name="jobs_update_job", server="jobs-mcp", description="Update an existing job", domain="jobs", resource="job", operation="update", intents=["update", "modify"], entities=["job"]),
#     ToolMetadata(name="jobs_delete_job", server="jobs-mcp", description="Delete a job", domain="jobs", resource="job", operation="delete", intents=["delete", "remove"], entities=["job"]),
#     ToolMetadata(name="jobs_get_job_status", server="jobs-mcp", description="Get the execution status of a job", domain="jobs", resource="job", operation="read", intents=["find", "describe"], entities=["job"]),
#     ToolMetadata(name="jobs_get_group_jobs", server="jobs-mcp", description="Get all jobs assigned to a specific group", domain="jobs", resource="job", operation="read", intents=["list", "find", "count"], entities=["job", "group"], relationships=["job_belongs_to_group"]),
#     ToolMetadata(name="jobs_add_job_to_group", server="jobs-mcp", description="Assign a job to a group", domain="jobs", resource="job", operation="write", intents=["create", "add"], entities=["job", "group"], relationships=["job_belongs_to_group"]),
#     ToolMetadata(name="jobs_remove_job_from_group", server="jobs-mcp", description="Remove a job from a group", domain="jobs", resource="job", operation="delete", intents=["delete", "remove"], entities=["job", "group"], relationships=["job_belongs_to_group"]),
#     ToolMetadata(name="jobs_get_groups", server="jobs-mcp", description="List all job groups", domain="jobs", resource="group", operation="read", intents=["list", "find"], entities=["group"]),
#     ToolMetadata(name="jobs_create_group", server="jobs-mcp", description="Create a new job group", domain="jobs", resource="group", operation="write", intents=["create"], entities=["group"]),
#     ToolMetadata(name="jobs_get_job_logs", server="jobs-mcp", description="Get execution logs for a job", domain="jobs", resource="job", operation="read", intents=["find", "list"], entities=["job", "log"]),
# ]

# DEVICES_TOOLS = [
#     ToolMetadata(name="devices_get_devices", server="devices-mcp", description="List all registered devices", domain="devices", resource="device", operation="read", intents=["list", "find", "count"], entities=["device"]),
#     ToolMetadata(name="devices_get_device", server="devices-mcp", description="Get details of a specific device", domain="devices", resource="device", operation="read", intents=["find", "describe"], entities=["device"]),
#     ToolMetadata(name="devices_register_device", server="devices-mcp", description="Register a new device", domain="devices", resource="device", operation="write", intents=["create"], entities=["device"]),
#     ToolMetadata(name="devices_delete_device", server="devices-mcp", description="Delete a device permanently", domain="devices", resource="device", operation="delete", intents=["delete", "remove"], entities=["device"], risk="high", permissions=["device.delete"]),
#     ToolMetadata(name="devices_get_device_status", server="devices-mcp", description="Get online/offline status of a device", domain="devices", resource="device", operation="read", intents=["find", "describe"], entities=["device"]),
#     ToolMetadata(name="devices_get_group_devices", server="devices-mcp", description="Get all devices belonging to a group", domain="devices", resource="device", operation="read", intents=["list", "find"], entities=["device", "group"]),
#     ToolMetadata(name="devices_update_device", server="devices-mcp", description="Update device configuration", domain="devices", resource="device", operation="update", intents=["update", "modify"], entities=["device", "config"]),
#     ToolMetadata(name="devices_reboot_device", server="devices-mcp", description="Reboot a device remotely", domain="devices", resource="device", operation="admin", intents=["restart"], entities=["device"], risk="medium"),
#     ToolMetadata(name="devices_get_device_metrics", server="devices-mcp", description="Get telemetry metrics from a device", domain="devices", resource="device", operation="read", intents=["find"], entities=["device", "metric"]),
#     ToolMetadata(name="devices_get_device_logs", server="devices-mcp", description="Get logs from a device", domain="devices", resource="device", operation="read", intents=["find", "list"], entities=["device", "log"]),
# ]

# USERS_TOOLS = [
#     ToolMetadata(name="users_get_users", server="users-mcp", description="List all users", domain="users", resource="user", operation="read", intents=["list", "find"], entities=["user"]),
#     ToolMetadata(name="users_get_user", server="users-mcp", description="Get details of a specific user", domain="users", resource="user", operation="read", intents=["find", "describe"], entities=["user"]),
#     ToolMetadata(name="users_create_user", server="users-mcp", description="Create a new user account", domain="users", resource="user", operation="write", intents=["create"], entities=["user"]),
#     ToolMetadata(name="users_delete_user", server="users-mcp", description="Delete a user account", domain="users", resource="user", operation="delete", intents=["delete", "remove"], entities=["user"], risk="high"),
#     ToolMetadata(name="users_update_user", server="users-mcp", description="Update user profile information", domain="users", resource="user", operation="update", intents=["update", "modify"], entities=["user"]),
#     ToolMetadata(name="users_get_user_roles", server="users-mcp", description="Get roles assigned to a user", domain="users", resource="role", operation="read", intents=["list", "find"], entities=["user", "role", "permission"]),
#     ToolMetadata(name="users_assign_role", server="users-mcp", description="Assign a role to a user", domain="users", resource="role", operation="write", intents=["create", "add"], entities=["user", "role"]),
#     ToolMetadata(name="users_revoke_role", server="users-mcp", description="Revoke a role from a user", domain="users", resource="role", operation="delete", intents=["delete", "remove"], entities=["user", "role"]),
# ]


# # ═══════════════════════════════════════════════════════════════
# # COMBINE ALL TOOLS
# # ═══════════════════════════════════════════════════════════════

# ALL_TOOLS = (
#     KUBERNETES_TOOLS
#     + KAFKA_TOOLS
#     + JIRA_TOOLS
#     + GITHUB_TOOLS
#     + DATABASE_TOOLS
#     + MONITORING_TOOLS
#     + CICD_TOOLS
#     + JOBS_TOOLS
#     + DEVICES_TOOLS
#     + USERS_TOOLS
# )


# # ═══════════════════════════════════════════════════════════════
# # TEST QUERIES
# # ═══════════════════════════════════════════════════════════════

# TEST_QUERIES = [
#     "How many jobs do I have which are added to some groups?",
#     "Show me the logs of the payment pod",
#     "Why is my Kafka consumer slow?",
#     "Delete the old staging Kafka topic",
#     "Create a Jira ticket for the deployment failure",
#     "Scale the payment service to 5 replicas",
#     "Find all devices that are offline",
#     "List all open pull requests on GitHub",
#     "What is the replication status of the database?",
#     "Restart the failed payment service",
#     "Show me active alerts in monitoring",
#     "Trigger the CI/CD pipeline for the main branch",
#     "Rollback the production deployment",
#     "How many database connections are active?",
#     "Get the test results from the latest build",
# ]


# # ═══════════════════════════════════════════════════════════════
# # MAIN DEMO
# # ═══════════════════════════════════════════════════════════════

# async def main():
#     print("=" * 70)
#     print("  ToolR Demo -- 100+ MCP Tools Test")
#     print("=" * 70)

#     # -- Step 1: Create router --
#     router = ToolRouter(config=ToolRConfig(
#         max_tools=5,
#         max_tool_tokens=4000,
#     ))

#     # -- Step 2: Register all tools --
#     print(f"\n[+] Registering {len(ALL_TOOLS)} tools across {len(set(t.server for t in ALL_TOOLS))} MCP servers...")
#     start = time.perf_counter()
#     router.register_tools(ALL_TOOLS)
#     reg_time = (time.perf_counter() - start) * 1000
#     print(f"    OK - Registered in {reg_time:.1f}ms")

#     # -- Step 3: Index --
#     print("\n[+] Building search index (embeddings + BM25)...")
#     start = time.perf_counter()
#     await router.index()
#     idx_time = (time.perf_counter() - start) * 1000
#     print(f"    OK - Indexed in {idx_time:.1f}ms")

#     # -- Stats --
#     stats = router.get_stats()
#     print(f"\n[*] Router Stats:")
#     print(f"    Total tools:  {stats['total_tools']}")
#     print(f"    Domains:      {', '.join(sorted(stats['domains']))}")
#     print(f"    Entities:     {len(stats['entities'])} unique entities")

#     # -- Step 4: Run queries --
#     print("\n" + "=" * 70)
#     print("  RETRIEVAL RESULTS")
#     print("=" * 70)

#     total_tokens_if_all = sum(t.estimate_tokens() for t in ALL_TOOLS)

#     for i, query in enumerate(TEST_QUERIES, 1):
#         print(f"\n{'-' * 70}")
#         print(f"  Query {i}: \"{query}\"")
#         print(f"{'-' * 70}")

#         tools = await router.retrieve(query)
#         metrics = router.last_metrics

#         selected_tokens = sum(
#             t.input_schema.__len__() + len(t.name) + len(t.description)
#             for t in tools
#         )

#         print(f"\n  >> Selected {len(tools)} tools (from {metrics.tools_available} available):")
#         for tool in tools:
#             print(f"     * {tool.name:<35} [{tool.server}]")
#             print(f"       {tool.description}")

#         print(f"\n  Pipeline:")
#         print(f"     Available:      {metrics.tools_available}")
#         print(f"     Retrieved:      {metrics.tools_retrieved_initial}")
#         print(f"     After filter:   {metrics.tools_after_filter}")
#         print(f"     Final:          {metrics.tools_final}")
#         print(f"     Latency:        {metrics.total_latency_ms:.1f}ms")
#         print(f"     Tokens saved:   ~{metrics.estimated_tokens_saved}")

#     # -- Summary --
#     print("\n" + "=" * 70)
#     print("  SUMMARY")
#     print("=" * 70)
#     print(f"\n  Total tools registered:   {len(ALL_TOOLS)}")
#     print(f"  Tokens if ALL sent:       ~{total_tokens_if_all}")
#     print(f"  Tools returned per query: <=5")
#     print(f"  Context reduction:        ~{(1 - 5/len(ALL_TOOLS))*100:.0f}%+")
#     print()

#     # -- Interactive mode --
#     print("=" * 70)
#     print("  INTERACTIVE MODE -- Type your own queries (type 'quit' to exit)")
#     print("=" * 70)

#     while True:
#         try:
#             query = input("\n> Your query: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             break

#         if not query or query.lower() in ("quit", "exit", "q"):
#             print("\nBye!")
#             break

#         tools = await router.retrieve(query)
#         metrics = router.last_metrics

#         print(f"\n  >> {len(tools)} tools selected (from {metrics.tools_available}):")
#         for tool in tools:
#             print(f"     * {tool.name:<35} [{tool.server}]")
#             print(f"       {tool.description}")
#         print(f"\n  Latency: {metrics.total_latency_ms:.1f}ms | Tokens saved: ~{metrics.estimated_tokens_saved}")


# if __name__ == "__main__":
#     asyncio.run(main())

"""
ToolR Demo — 50 Tools with EXTREMELY Detailed Descriptions | max_tools=8
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

This script defines 50 tools across 5 domains (Messaging, Security, 
Incident Management, CI/CD, and Analytics) with VERY LONG, detailed 
descriptions containing specific scenarios, use cases, and examples 
to ensure perfect retrieval accuracy.
"""

import asyncio
import time
from typing import List

from toolr import ToolRouter, ToolRConfig, ToolMetadata


# ═══════════════════════════════════════════════════════════════
# HELPER FUNCTION
# ═══════════════════════════════════════════════════════════════

def make_tool(**kwargs):
    """Create a ToolMetadata instance."""
    return ToolMetadata(**kwargs)


# ═══════════════════════════════════════════════════════════════
# DOMAIN 1: MESSAGING & QUEUES (10 tools with VERY LONG descriptions)
# ═══════════════════════════════════════════════════════════════

MESSAGING_TOOLS = []

list_message_queues = make_tool(
    name="list_message_queues",
    server="messaging-mcp",
    description="""Retrieve a complete inventory of all message queues, topics, and exchanges currently configured in your messaging infrastructure. This includes Amazon SQS queues (both Standard and FIFO types), RabbitMQ exchanges and queues, Apache Kafka topics with their partition counts, and any custom message brokers. The response includes detailed metadata for each queue such as: unique queue ARN (Amazon Resource Name) or name, queue type (Standard, FIFO, or Dead Letter Queue), current message count (including those in flight and those available for processing), approximate age of the oldest message in the queue, queue creation timestamp, configured retention period in days, and any dead-letter queue configurations. Additionally, for Kafka topics, the response includes partition count, replication factor, and current leader broker information. For RabbitMQ, it shows exchange type (direct, topic, fanout, headers) and binding information. This tool is the essential first step before performing any messaging operation such as sending messages, receiving messages, deleting queues, or managing subscriptions. Without this initial discovery, you cannot proceed with any queue-specific operations because you need the exact queue names, ARNs, or identifiers to interact with them. The tool uses pagination to handle large numbers of queues and returns results sorted by creation date with the newest queues first. It also provides health status indicators for each queue showing whether the queue is active, in a degraded state, or experiencing backpressure."""
)

get_queue_details = make_tool(
    name="get_queue_details",
    server="messaging-mcp",
    description="""Fetch comprehensive, deep-dive configuration details and current runtime metrics for a specific message queue that you have already identified using the list_message_queues tool. This requires the exact queue name, ARN, or identifier that was returned in the list operation. The detailed response includes: complete queue configuration such as visibility timeout (the duration messages are hidden after being received), message retention period (how long messages persist before being automatically deleted), maximum message size in bytes, delivery delay (how long messages are delayed before becoming available), receive message wait time (long polling duration), and whether the queue supports server-side encryption (SSE). For FIFO queues, it also shows content-based deduplication settings and message group ID requirements. The tool also returns real-time operational metrics including: current approximate number of messages in the queue (available for processing), messages that are currently in flight (being processed by consumers), messages that are delayed and not yet visible, the oldest message age in seconds, average message processing time, and consumer count (number of active consumers connected to the queue). Additionally, the response includes dead-letter queue (DLQ) configuration if enabled, showing the DLQ ARN, max receive count before moving to DLQ, and the number of messages currently in the DLQ. For Kafka topics, it provides partition leader distribution, ISR (in-sync replica) status, and consumer group offsets. For RabbitMQ, it shows memory usage, disk space, and connection count. This detailed information is essential before performing any management operation like purging messages, deleting the queue, or modifying configuration. The tool also validates that the queue exists and provides error details if the specified queue name is invalid or inaccessible."""
)
get_queue_details.dependencies = ["list_message_queues"]

send_message_to_queue = make_tool(
    name="send_message_to_queue",
    server="messaging-mcp",
    description="""Publish or send a new message to a specified message queue for asynchronous processing by downstream consumers or microservices. This tool requires the queue name obtained from the list_message_queues operation, ensuring you are sending to a valid and existing queue. You must provide the message payload which can be either a JSON object, plain text string, or binary data (base64 encoded). The tool supports multiple optional parameters to control message behavior: message attributes (custom metadata key-value pairs for filtering or routing), message deduplication ID (for FIFO queues to prevent duplicate messages), message group ID (for FIFO queues to organize messages into groups), and delivery delay in seconds (from 0 to 900 seconds, allowing you to delay message visibility). For SQS, the maximum message size is 256KB, and for larger payloads the tool automatically handles multipart or chunked uploads. The response includes a unique message ID (for tracking and logging), the MD5 checksum of the message body (for integrity verification), and the sequence number (for FIFO queues). The tool also calculates and returns the message size in bytes and provides a warning if the message exceeds recommended size limits. Before sending, the tool validates the queue type and ensures compatibility: for FIFO queues it enforces message group ID and deduplication ID requirements; for Standard queues these are optional. For RabbitMQ, it supports routing keys and exchange binding parameters. For Kafka, it allows specifying partition keys for deterministic partitioning. This tool is fundamental for event-driven architectures, decoupled microservices, and any asynchronous communication patterns where one service needs to notify or trigger another service without blocking."""
)
send_message_to_queue.dependencies = ["get_queue_details"]

receive_message_from_queue = make_tool(
    name="receive_message_from_queue",
    server="messaging-mcp",
    description="""Consume, retrieve, or poll for one or more messages from a specific message queue for processing by your application. This tool requires the queue name obtained from list_message_queues, ensuring you are accessing a valid queue. You can specify the maximum number of messages to receive in a single call (from 1 to 10 for SQS, configurable for other brokers), and a visibility timeout (in seconds, default 30 seconds) during which the received messages are hidden from other consumers to prevent duplicate processing. The tool supports long polling by allowing you to set a wait time (from 0 to 20 seconds) that causes the call to wait for messages to arrive if the queue is empty, reducing unnecessary empty responses and costs. The response includes each retrieved message with its unique receipt handle (required for deletion or changing visibility), the message body (the actual payload you sent), any message attributes (metadata), the message ID, and the approximate receive count (how many times the message has been received but not deleted). For FIFO queues, the response also includes the message group ID and deduplication ID. The tool provides detailed status information including whether the queue was empty, the total number of messages received, and the processing timestamp. After receiving a message, you must delete it using delete_message_from_queue after successful processing to prevent it from reappearing. The tool also handles network timeouts gracefully and provides retry logic for transient failures. This is the core operation for any message-driven application where workers or consumers need to fetch and process work items from a queue."""
)
receive_message_from_queue.dependencies = ["get_queue_details"]

delete_message_from_queue = make_tool(
    name="delete_message_from_queue",
    server="messaging-mcp",
    description="""Permanently remove a processed message from a message queue after your application has successfully handled it. This tool is critical for preventing duplicate processing and ensuring that messages are not re-queued and processed multiple times. It requires two mandatory identifiers: the queue name (obtained from list_message_queues) and the receipt handle (which you received from the receive_message_from_queue operation). The receipt handle is a unique identifier that ties the deletion request to the specific message instance, ensuring you only delete messages that your consumer actually received and processed. If you attempt to delete a message using an invalid or expired receipt handle (messages have a limited visibility timeout), the operation will fail and return an error explaining the reason. The tool performs a validation check to confirm that the queue exists and that the receipt handle corresponds to a valid message before proceeding with the deletion. Once deleted, the message is permanently removed and cannot be recovered (unless you have configured a dead-letter queue or backup system). The response confirms successful deletion with a timestamp and the message ID that was removed. For FIFO queues, the tool maintains strict ordering and ensures that messages within a message group are processed and deleted in the correct sequence. This operation should be performed immediately after successful processing of the message to avoid the visibility timeout expiration, which would cause the message to become visible again and potentially be processed by another consumer. The tool provides detailed error messages for common failure scenarios: invalid receipt handle, queue not found, insufficient permissions, or attempts to delete a message from a queue that has been purged or deleted."""
)
delete_message_from_queue.dependencies = ["receive_message_from_queue"]

purge_message_queue = make_tool(
    name="purge_message_queue",
    server="messaging-mcp",
    description="""Delete or remove ALL messages currently in a message queue in a single, irreversible operation. This is a powerful and potentially dangerous administrative tool that empties the queue completely, including all pending messages, messages in flight, delayed messages, and dead-letter queue messages. It requires the queue name obtained from list_message_queues and an explicit confirmation parameter (confirm=true) to prevent accidental purges. The tool performs a safety check to ensure that the queue is not currently being used by critical production processes (by checking for active consumers and recent activity). If the queue has more than 1000 messages, the tool provides an estimate of the purge duration and suggests using the gradual deletion approach instead. The purge operation is atomic and cannot be partially undone - once confirmed, all messages are immediately deleted from the queue storage. The response includes the approximate number of messages that were purged, the queue ARN, and the timestamp of the purge operation. For SQS, this operation can take a few seconds to propagate across all storage nodes, and the tool provides a status indicator showing completion progress. For Kafka topics, this operation resets consumer offsets to the end of the partition. For RabbitMQ, it purges all messages from the queue and resets message counts. This tool is useful for clearing test queues, recovering from backlog emergencies where millions of messages have accumulated, or decommissioning queues. However, it should be used with extreme caution in production environments as it cannot be undone and may cause data loss if messages contain unprocessed business transactions. The tool logs this operation with the user ID and timestamp for audit purposes and sends a notification to the security team for review when performed on production queues."""
)
purge_message_queue.dependencies = ["get_queue_details"]

create_message_queue = make_tool(
    name="create_message_queue",
    server="messaging-mcp",
    description="""Provision, create, or initialize a brand new message queue with full custom configuration according to your specific application requirements. This tool allows you to define the queue type and all associated parameters. Mandatory parameters include: a unique queue name that follows naming conventions (alphanumeric, hyphens, underscores, max 80 characters for SQS), and the queue type (Standard for high-throughput unordered processing, or FIFO for strictly ordered message processing with exactly-once semantics). For FIFO queues, you must also specify content-based deduplication (using MD5 of the message body) or message-based deduplication using a deduplication ID. Optional configuration parameters include: visibility timeout in seconds (default 30, max 43200 for SQS), message retention period in days (default 4, max 14), maximum message size in bytes (default 256KB, max 256KB for SQS), delivery delay in seconds (default 0, max 900), and receive message wait time (for long polling). You can also configure a dead-letter queue by specifying the DLQ ARN and the maximum receive count (number of times a message can be received before moving to DLQ). For RabbitMQ, you can specify exchange bindings, queue durability, auto-delete behavior, and TTL settings. For Kafka, you specify partition count, replication factor, retention policy in hours, and cleanup policy (delete or compact). The tool validates all parameters against broker limits and provides helpful error messages for invalid configurations. After successful creation, the response includes the new queue ARN, the queue URL, creation timestamp, and the complete configuration summary. The new queue begins accepting messages immediately. This is a fundamental tool for system architects and developers setting up new applications that require asynchronous communication patterns."""
)

delete_message_queue = make_tool(
    name="delete_message_queue",
    server="messaging-mcp",
    description="""Permanently and irreversibly remove or destroy an entire message queue and all its configuration, along with ALL messages remaining in the queue. This is the most destructive messaging operation and requires explicit confirmation and safety checks before execution. The tool requires the queue name obtained from list_message_queues and a mandatory confirmation parameter (confirm=true) along with the queue name typed twice for additional safety. Before deleting, the tool performs several critical safety checks: it verifies that the queue is not currently in use by any active consumers (by checking for connected consumers and in-flight messages), it checks the number of pending messages and warns if there are more than 100 messages, and it ensures that the queue is not referenced by any application configuration or dead-letter queue configuration. If the queue has pending messages, the tool provides options to either purge the queue first (using purge_message_queue) or proceed with deletion (which automatically deletes all messages). For FIFO queues, the tool checks that there are no active transactions or in-progress message groups that would be interrupted by deletion. For Kafka, this operation deletes the topic and all its partitions after ensuring it's not the target of any active producers or consumers. For RabbitMQ, it removes the queue and all its bindings. The operation cannot be undone - once a queue is deleted, all configuration, messages, and metadata are permanently lost unless you have backups (which are rare for message queues). The tool provides a comprehensive post-deletion summary including the time of deletion, the number of messages that were lost, and the queue ARN. For security and compliance, this operation is logged with the user ID, timestamp, and IP address, and triggers an alert to infrastructure administrators when performed on production queues."""
)
delete_message_queue.dependencies = ["get_queue_details"]

list_queue_subscriptions = make_tool(
    name="list_queue_subscriptions",
    server="messaging-mcp",
    description="""Display and enumerate all currently configured subscriptions, endpoints, and consumers attached to a specific message queue. This tool requires the queue name obtained from list_message_queues and provides a comprehensive inventory of everything that is connected to your message queue. The response includes: list of consumer groups (for Kafka) with their current offsets and lag, list of subscribers (for SNS topics that feed into the queue), list of Lambda functions that are configured as event sources for the queue, list of HTTP endpoints (for SQS or RabbitMQ), and list of active connections (for RabbitMQ). For each subscription, the tool returns detailed metadata: subscription ID or ARN, endpoint URL or service name, protocol (HTTP, HTTPS, SQS, Lambda, email, SMS), filter policy (which determines which messages are delivered to this subscriber), subscription status (active, pending, disabled), creation timestamp, and the last time a message was sent to this subscriber. For Kafka consumers, it shows the consumer group ID, current partition assignments, and lag metrics. For RabbitMQ, it shows the consumer tag, prefetch count, and acknowledgment mode. The tool also provides real-time metrics for each subscription including: messages delivered in the last hour, average delivery latency, success rate (percentage of successful deliveries), and any recent errors. This is invaluable for auditing message flow, troubleshooting delivery issues, understanding message routing, and ensuring that messages are being consumed by the intended services. It also helps identify orphaned or unused subscriptions that can be cleaned up for cost optimization."""
)
list_queue_subscriptions.dependencies = ["get_queue_details"]

subscribe_to_queue = make_tool(
    name="subscribe_to_queue",
    server="messaging-mcp",
    description="""Create, establish, or configure a new subscription or consumer endpoint that will receive messages from a specific queue. This is a critical operation for setting up event-driven architectures where services need to consume messages from a queue. The tool requires the queue name from list_message_queues and the endpoint details (the destination that will receive messages). For SQS, this typically means creating an SNS subscription or configuring a Lambda event source mapping. For RabbitMQ, this means creating a consumer binding with a routing key. For Kafka, this means creating a new consumer group with the desired partition assignment strategy. The tool supports multiple endpoint types: HTTP/HTTPS endpoints (webhooks), SQS queues (queue-to-queue subscriptions), Lambda functions (serverless consumers), email addresses, SMS numbers, and other custom endpoints. You must specify the protocol (HTTP, HTTPS, SQS, Lambda, email, SMS) and the endpoint ARN or URL. Optional parameters include: filter policy (JSON document that defines which messages should be delivered to this subscriber based on message attributes), dead-letter queue configuration for the subscription, retry policy (number of retries on failure), and delivery delay. For FIFO queues, you can specify a content-based deduplication policy. The tool validates that the endpoint exists and is accessible before creating the subscription. The response includes the subscription ID or ARN, creation timestamp, and complete subscription configuration. The subscription begins receiving messages immediately after creation. This tool is essential for connecting different microservices, integrating external systems, and building event-driven architectures where messages need to flow from producers to multiple consumers."""
)
subscribe_to_queue.dependencies = ["get_queue_details"]

MESSAGING_TOOLS.extend([
    list_message_queues,
    get_queue_details,
    send_message_to_queue,
    receive_message_from_queue,
    delete_message_from_queue,
    purge_message_queue,
    create_message_queue,
    delete_message_queue,
    list_queue_subscriptions,
    subscribe_to_queue
])


# ═══════════════════════════════════════════════════════════════
# DOMAIN 2: SECURITY & ACCESS (10 tools with VERY LONG descriptions)
# ═══════════════════════════════════════════════════════════════

SECURITY_TOOLS = []

list_iam_users = make_tool(
    name="list_iam_users",
    server="security-mcp",
    description="""Retrieve a complete list of all Identity and Access Management (IAM) users configured in your organization's cloud environment. This includes every human user account, service account, and machine identity that has been created in the system. The response provides comprehensive user metadata including: the username (unique identifier), user ID (immutable internal identifier), ARN (Amazon Resource Name), creation timestamp, password last used date, MFA (Multi-Factor Authentication) status indicating whether the user has enabled two-factor authentication (enabled or disabled), the MFA device type (virtual or hardware), and the list of access keys associated with each user. For each access key, the response shows the key ID, creation date, last used date, and status (active or inactive). The tool also provides user activity metrics including: last login timestamp, number of days since last login, total API calls made in the last 30 days, and any recent security events (such as failed login attempts). Additionally, the response includes group memberships showing which IAM groups the user belongs to, and a summary of policies attached directly to the user (including managed policies and inline policies). The tool uses pagination to handle large numbers of users (up to thousands) and returns users sorted by creation date with the newest users first. For organizational governance, the tool also flags users that violate security best practices: users without MFA enabled, users with no login activity for over 90 days, users with administrative privileges, and users with excessive or unused access keys. This is the essential starting point for any user-related security operation such as granting access, modifying permissions, assigning roles, or rotating credentials."""
)

get_iam_user_details = make_tool(
    name="get_iam_user_details",
    server="security-mcp",
    description="""Fetch extremely detailed information and complete configuration about a specific IAM user, including all associated permissions, policies, groups, access keys, and security settings. This tool requires the username obtained from the list_iam_users operation. The response provides a comprehensive security audit of the user including: complete user metadata (username, user ID, ARN, creation timestamp), full password policy details (including last password change date, password age in days, and whether the password requires reset on next login), MFA configuration details (device type, serial number, and whether MFA is enabled), and a complete list of all access keys (key IDs, creation dates, status, last used dates, and the services that last used each key). The tool also returns all group memberships with group names, group IDs, and the policies attached to each group. It provides all directly attached managed policies (policy names, policy ARNs, and policy versions) and inline policies (policy names and document versions). For each policy, it shows the policy document in JSON format, allowing you to see exactly what permissions are granted. The tool also shows the user's permission boundary (a policy that limits the maximum permissions the user can have), any assume role policies that allow the user to assume other roles, and any service-linked roles. Additionally, the response includes operational metrics: total number of API calls made by this user in the last 7 days, most frequently accessed services, and any recent policy changes (with timestamps and who made the change). For security auditing, the tool identifies and highlights any security risks: over-permissive policies, unused permissions, MFA not enabled, old access keys that should be rotated, and accounts with no activity for extended periods. This comprehensive view is essential before modifying permissions, performing security audits, troubleshooting access issues, or implementing least privilege access control."""
)
get_iam_user_details.dependencies = ["list_iam_users"]

list_iam_roles = make_tool(
    name="list_iam_roles",
    server="security-mcp",
    description="""Display and enumerate all IAM roles available in your cloud account along with their associated trust policies, permissions, and the services that can assume them. This is essential for understanding service-to-service permissions and enabling secure access between cloud services. The response includes for each role: role name, role ID, ARN (Amazon Resource Name), creation timestamp, description, and the maximum session duration in seconds. The most important part is the trust policy (assume role policy) which shows which services, users, or accounts can assume this role - for example, EC2 instances, Lambda functions, ECS tasks, or external AWS accounts. The tool also lists all managed and inline policies attached to each role with their names, ARNs, and policy documents in JSON format, showing exactly what actions and resources the role can access. For each policy, it shows the policy version and whether it is attached at the role level or through a permissions boundary. The tool provides usage statistics: the number of times each role was assumed in the last 30 days, the average duration of role sessions, and the services that most frequently use this role. For organizational governance, the tool identifies roles that are over-permissive (using wildcard resources or actions), roles that haven't been used recently (over 90 days), and roles with vulnerabilities (such as overly broad trust policies that allow any AWS service to assume the role). For compliance, it also shows whether the role uses AWS managed policies or custom policies, and flags any roles that contain high-risk actions (like s3:DeleteBucket or ec2:TerminateInstances). This is the critical tool for understanding service permissions before granting access or troubleshooting permission issues."""
)

assign_iam_role = make_tool(
    name="assign_iam_role",
    server="security-mcp",
    description="""Attach, assign, or grant an IAM role to a specific IAM user, service, or resource (such as an EC2 instance profile, Lambda function, ECS task definition, or Kubernetes service account) to grant the permissions defined in that role's policy. This is a fundamental security operation for enabling services to access cloud resources. The tool requires two essential inputs: the role name (obtained from list_iam_roles) and the target identifier (username from list_iam_users for user assignments, or instance ID, function ARN, or task definition ARN for service assignments). Before attaching, the tool performs validation checks: it verifies that the target exists and is in a valid state, checks that the role is not already attached to the target, and ensures that the trust policy of the role includes the target service. The tool provides detailed feedback about the attachment: the role ARN attached, the target ARN, the timestamp of attachment, and a summary of all permissions granted by all policies in the role. For EC2 instances, it attaches the role as an instance profile. For Lambda functions, it updates the function's execution role. For ECS tasks, it updates the task execution role. For users, it adds the user to the role's trust policy. The tool also provides a risk assessment showing the security implications of the role assignment, including: the number of high-risk actions granted (like delete, terminate, or modify security group actions), the number of resources that can be affected, and a comparison with the principle of least privilege. This feedback helps administrators make informed decisions about granting access. The tool also supports batch assignments where a single role can be assigned to multiple targets in one operation. After assignment, the permissions take effect immediately (or within seconds for some services). This is essential for setting up new services, granting emergency access, or implementing role-based access control."""
)
assign_iam_role.dependencies = ["list_iam_roles"]

revoke_iam_role = make_tool(
    name="revoke_iam_role",
    server="security-mcp",
    description="""Detach, remove, or revoke an IAM role from a user, service, or resource to immediately remove all permissions granted by that role. This is a critical security operation for revoking access in emergency situations, during decommissioning, or when a security incident occurs. The tool requires two inputs: the role name (from list_iam_roles) and the target identifier (username from list_iam_users or service ARN). Before revoking, the tool performs safety checks: it asks for confirmation if the role is the only one attached to the target, warns if the target has no other roles (would lose all permissions), and checks if the target is a production service with high usage. The tool provides a detailed impact assessment: the number of permissions being revoked, the specific actions and resources affected, and a list of any services that would be disrupted by the revocation. For EC2 instances, it removes the instance profile. For Lambda functions, it clears the execution role. For users, it removes the role from the trust policy or detaches it from the IAM user. The tool also supports a dry-run mode where you can see the impact without actually making the change. The response includes confirmation of successful revocation with the timestamp, the role ARN that was removed, and the updated permissions summary for the target. For security audit purposes, this operation is logged with high detail including the user who performed the operation, the target, the time, and the reason (if provided). After revocation, permissions are removed immediately, and any resources that were accessible using the role become inaccessible. This tool should be used with extreme caution in production environments as it can cause service outages if critical permissions are removed without proper planning."""
)
revoke_iam_role.dependencies = ["list_iam_roles", "assign_iam_role"]

list_ssh_keys = make_tool(
    name="list_ssh_keys",
    server="security-mcp",
    description="""Display a complete list of all SSH public keys that are currently registered and authorized in the system for authenticating users or services to compute resources. This includes both user SSH keys (for developer access to EC2 instances) and service SSH keys (for automated access between services). The response provides detailed metadata for each SSH key: the key ID (unique identifier), key name or comment (descriptive label), the complete public key fingerprint (MD5 or SHA256 hash used for identification), the key type (RSA, ECDSA, ED25519), the key length in bits, the associated username or service account that owns the key, the creation timestamp, and the last used timestamp (the last time this key was used to authenticate). The tool also shows the key status (active or inactive), the expiration date if configured, and the number of times the key has been used for authentication. For each key, it provides a detailed fingerprint that can be compared with known keys to detect unauthorized additions. The tool helps in key lifecycle management by identifying: keys that have never been used (suspicious), keys that haven't been used for over 90 days (candidates for rotation), keys approaching expiration, and duplicate keys (same public key registered for multiple users). Additionally, the response shows which compute resources (EC2 instances, Bastion hosts) each key is authorized on, based on the authorized_keys files or AWS EC2 key pair configurations. This comprehensive view is essential before removing any SSH key, rotating keys for security compliance, or auditing user access to your infrastructure."""
)

add_ssh_key = make_tool(
    name="add_ssh_key",
    server="security-mcp",
    description="""Register, upload, or import a new SSH public key for a specific user or service account to enable secure key-based authentication to compute resources. This is a fundamental security operation for granting infrastructure access to developers, automated systems, or CI/CD pipelines. The tool requires the username (from list_iam_users) and the complete SSH public key content in standard OpenSSH format (starting with 'ssh-rsa', 'ssh-ed25519', 'ecdsa-sha2-nistp256', etc., followed by the base64-encoded key material and an optional comment). The tool performs extensive validation on the key before registration: it verifies that the key is in a valid format (OpenSSH or RFC 4716), ensures the key is not already registered for another user (to prevent duplication), checks that the key has sufficient bit length (minimum 2048 bits for RSA, 256 bits for ECDSA, 256 bits for ED25519), and validates that the key is not malformed or corrupted. The tool also performs security checks to ensure the key is not using deprecated or weak algorithms (like DSA or old RSA with 1024 bits). When the key is successfully registered, the response includes: the key ID assigned to this key, the key fingerprint (SHA256 or MD5 hash) for verification, a summary of the key metadata (type, size, creation timestamp), and the expiration date (if configured). For AWS EC2 instances, this key is added to the EC2 key pair registry and can be used when launching new instances. For SSH bastion hosts, the key is added to the authorized_keys file for the user. The tool also provides the option to set an expiration date for the key (enforcing key rotation policies) and to add descriptive tags for organization. After addition, the key becomes immediately available for authentication. This tool is essential for onboarding new developers, setting up automated systems, and implementing secure, password-less SSH access to your cloud infrastructure."""
)
add_ssh_key.dependencies = ["list_iam_users"]

remove_ssh_key = make_tool(
    name="remove_ssh_key",
    server="security-mcp",
    description="""Permanently delete, revoke, or remove a registered SSH public key from the system to prevent further authentication using that key. This is a critical security operation for key rotation, offboarding users, responding to security incidents, or decommissioning compromised keys. The tool requires the key ID from list_ssh_keys and the username (from list_iam_users) to ensure the key belongs to the correct user. Before removal, the tool performs safety checks: it asks for confirmation, provides the key fingerprint and creation date to verify you are removing the correct key, warns if this is the only key registered for the user (which would leave them without SSH access), and checks if the key has been used recently to assess impact. The tool also validates that the key exists and is associated with the specified user. For AWS EC2 instances, this removes the key from the EC2 key pair registry (note: existing instances that used this key won't be affected unless you also remove the key from their authorized_keys). For SSH bastion hosts, this removes the key from the user's authorized_keys file immediately. The response includes confirmation of removal with the key fingerprint, the username, and the timestamp of removal. The tool also provides the ability to remove the key from all resources that it was authorized on, ensuring complete revocation. For compliance and security audit purposes, this operation is logged with high detail including who performed the removal, when, why (reason provided), and the fingerprint of the removed key. After removal, any attempts to authenticate using this key will fail immediately, and the user or service will need to use another authorized key. This tool is essential for maintaining security hygiene, implementing key rotation policies, and responding to security incidents involving compromised credentials."""
)
remove_ssh_key.dependencies = ["list_ssh_keys"]

list_security_groups = make_tool(
    name="list_security_groups",
    server="security-mcp",
    description="""Retrieve a comprehensive list of all security groups defined in your cloud infrastructure with their complete inbound and outbound firewall rule configurations. Security groups act as virtual firewalls controlling traffic to and from your cloud resources. The response provides detailed metadata for each security group: the group ID (unique identifier), group name (human-readable), description, VPC ID (which virtual network the group belongs to), and the creation timestamp. The most critical part is the complete ruleset for inbound (ingress) and outbound (egress) traffic. Each rule includes: the protocol (TCP, UDP, ICMP, or any), the port range (or specific port for ICMP), the source for inbound rules (IP CIDR range, other security group ID, or prefix list ID), and the destination for outbound rules. The tool also shows the direction (inbound or outbound) and the rule description. For each rule, it provides the rule ID and the rule action (allow or deny). The tool also shows the number of associated resources that are using each security group, helping you understand impact before making changes. For organizational governance, the tool identifies and flags: security groups with overly permissive rules (0.0.0.0/0 for inbound, especially on high ports like 22, 3389, 80, 443), security groups with unused rules, security groups with no resources attached (orphaned), and security groups that allow all traffic (any protocol, any port). The tool also calculates the total number of rules in each group and warns if you are approaching service limits. This is the essential starting point for any network security management operation such as creating new rules, modifying configurations, or auditing network access."""
)

rotate_secrets = make_tool(
    name="rotate_secrets",
    server="security-mcp",
    description="""Initiate and manage an automated secret rotation process for API keys, database passwords, application tokens, certificates, or any other sensitive credentials stored in your secret management system. This is a critical security compliance operation that ensures credentials are periodically changed to reduce the window of vulnerability. The tool requires the secret name, service name, or identifier for the credential you want to rotate. Before rotation, the tool performs a comprehensive impact assessment: it identifies all services and applications that currently use this secret (based on dependency mapping), determines the number of instances that would need to be restarted or reconfigured, estimates the downtime or disruption during rotation, and checks if the secret is currently in use by critical production systems. The tool supports multiple rotation strategies: immediate rotation (generates new credentials and updates all services at once), staged rotation (creates new credentials first, then gradually moves services to the new version), and blue-green rotation (creates new credentials while keeping old ones active until all services are migrated). The response includes: the new secret version ID, the timestamp of rotation, the old secret expiration time, and a detailed migration plan showing which services need to be updated. The tool also integrates with AWS Secrets Manager, HashiCorp Vault, Azure Key Vault, or GCP Secret Manager to handle the actual credential generation and storage. After successful rotation, the tool provides a compliance report showing that the secret now meets security best practices. For security, this operation is logged with the user ID, timestamp, and reason, and triggers alerts to the security team if performed on production secrets. This tool is essential for meeting security compliance standards (like SOC2, HIPAA, PCI-DSS) that require periodic credential rotation, and for responding to security incidents where credentials may have been compromised."""
)

SECURITY_TOOLS.extend([
    list_iam_users,
    get_iam_user_details,
    list_iam_roles,
    assign_iam_role,
    revoke_iam_role,
    list_ssh_keys,
    add_ssh_key,
    remove_ssh_key,
    list_security_groups,
    rotate_secrets
])


# ═══════════════════════════════════════════════════════════════
# DOMAIN 3: INCIDENT MANAGEMENT (10 tools with VERY LONG descriptions)
# ═══════════════════════════════════════════════════════════════

INCIDENT_TOOLS = []

list_incidents = make_tool(
    name="list_incidents",
    server="incident-mcp",
    description="""Retrieve a comprehensive list of all incident tickets, issues, or events currently tracked in your incident management system (such as PagerDuty, ServiceNow, JIRA Service Management, or Opsgenie). This includes incidents of all severity levels and statuses. The response provides complete incident metadata: unique incident ID or ticket number, incident title or subject, severity level (P1-Critical/System Down, P2-High/Service Impaired, P3-Medium/Partial Outage, P4-Low/Minor Issue), current status (Open/New, Investigating, In-Progress, Monitoring, Resolved, Closed, or Duplicate), the service or application affected by the incident, the component or subsystem that is experiencing issues, the assigned team or individual responsible for investigation, and the creation timestamp. Additionally, the tool returns time-based metrics: the duration the incident has been open (elapsed time in hours), the time since the last update, the time to first response (how long before a human started working on it), and the expected resolution time (based on SLA). The tool also shows the incident source (how it was created: monitoring alert, user report, manual ticket, or automated detection), the number of users or services affected (estimated impact), and the current urgency indicator. For organizational management, it identifies incidents that are at risk of breaching their SLA (service level agreement), incidents that have been open too long, incidents with no recent updates (stale), and the root cause (if already determined). The response is paginated and can be filtered by severity, status, affected service, or time range. This tool is the essential starting point for any incident-related operation such as investigating issues, assigning teams, resolving incidents, or performing post-incident reviews."""
)

get_incident_details = make_tool(
    name="get_incident_details",
    server="incident-mcp",
    description="""Fetch comprehensive and extremely detailed information about a specific incident, including the complete investigation history, all actions taken, logs, metrics, and the current resolution status. This tool requires the incident ID obtained from list_incidents. The response provides an exhaustive incident report including: full incident title and detailed description, complete timeline of events (chronological list of all actions, status changes, and updates), the impact analysis showing how many users or services were affected, the current root cause analysis (if known), and the detailed resolution steps taken. The tool also returns the incident's complete metadata: severity level (P1/P2/P3/P4), priority, urgency, creation timestamp, last updated timestamp, and the SLA compliance status (whether the incident is within or outside the SLA window). It shows the full assignment history: all teams and individuals that were ever assigned, the time they were assigned, and the assignment duration. The response includes all communication history: every comment added, who added it, timestamps, and the content (including internal notes and customer-facing updates). Additionally, the tool provides operational metrics: the number of alerts that triggered the incident, the number of systems affected, the service-level indicators (SLIs) impacted, and the root cause category (software bug, infrastructure issue, external dependency, human error). For security and compliance, it shows the escalation history (when the incident was escalated and to whom), and any regulatory or compliance requirements triggered by the incident. The tool also provides correlation information showing related incidents (similar issues that occurred before), linked change requests, and associated deployments. This comprehensive view is essential for understanding the full context of an incident, performing root cause analysis, and ensuring that incidents are properly resolved and documented."""
)
get_incident_details.dependencies = ["list_incidents"]

create_incident = make_tool(
    name="create_incident",
    server="incident-mcp",
    description="""Create, open, or report a new incident ticket in your incident management system to formally track, investigate, and resolve an issue or problem. This is the first step in the incident management lifecycle for any issue that requires escalation or formal tracking. The tool requires essential inputs: a descriptive title or summary of the issue, a detailed description explaining what is happening, the severity level (P1-Critical/System Down, P2-High/Service Impaired, P3-Medium/Partial Outage, P4-Low/Minor Issue), the affected service or application name, the impacted component or subsystem (if known), and the environment (production, staging, or development). Optional inputs include: the assignee or team to route the incident to, the incident source (monitoring alert, user report, manual ticket), the priority (high, medium, low), and any tags or labels for categorization. The tool performs validation checks: it verifies that the affected service exists in the CMDB, checks that the severity level is valid, and ensures all required fields are provided. For production P1/P2 incidents, the tool automatically triggers high-priority notifications (email, SMS, push notifications) to the on-call team. The response includes: the new incident ID (unique identifier), a link to the incident in the management system, the creation timestamp, and a summary of the configuration. The tool also provides a severity impact assessment showing how many users or services are potentially affected based on the service being reported. After creation, the incident is ready for investigation and can be updated using other incident management tools. This is essential for formalizing issue tracking, meeting SLA requirements, and ensuring that all incidents are properly documented and addressed."""
)

update_incident_status = make_tool(
    name="update_incident_status",
    server="incident-mcp",
    description="""Change, transition, or modify the current status of an existing incident to reflect its lifecycle progression from initial investigation to final resolution. This is a critical tool for tracking the incident lifecycle and maintaining accurate status visibility for all stakeholders. The tool requires the incident ID from list_incidents and the new status you want to set. Supported statuses typically include: New (just created), Investigating (actively analyzing the issue), In-Progress (working on a fix), Monitoring (fix applied, waiting for confirmation), Resolved (issue fixed and validated), Closed (issue fully complete and ready for post-mortem), or Duplicate (incident is a duplicate of another). You must also provide a comment or update describing what happened and why the status is changing. The tool performs validation checks: it verifies that the status transition is valid (e.g., you cannot go from Resolved back to Investigating without reopening), checks that the incident is in a state that allows the transition, and verifies that the user has permission to change status. The tool provides an SLA impact assessment: if you are changing to Resolved, it calculates whether the SLA was met or missed, and shows the resolution time compared to the SLA target. It also shows the total time the incident was in each status, providing transparency into the investigation and resolution process. For each status change, the tool automatically sends notifications to all stakeholders (assignees, teams, and watchers) via email, SMS, or push notification. For compliance, every status change is logged with the user ID, timestamp, old status, new status, and the provided comment. The tool also supports bulk status updates for multiple incidents at once (e.g., closing all resolved incidents from a major outage). This is essential for maintaining accurate incident status, providing visibility to stakeholders, and ensuring that SLA metrics are calculated correctly."""
)
update_incident_status.dependencies = ["get_incident_details"]

resolve_incident = make_tool(
    name="resolve_incident",
    server="incident-mcp",
    description="""Officially resolve, close, or complete an incident after the issue has been successfully fixed, validated, and all affected systems are confirmed to be operating normally. This is a significant milestone in the incident lifecycle and should only be performed after thorough verification. The tool requires the incident ID from list_incidents and a comprehensive resolution summary that must include: the root cause of the incident (what went wrong), the resolution steps taken (what actions were performed to fix it), any preventive actions implemented (to prevent recurrence), the duration of the incident (time from creation to resolution), and the impact (how many users or services were affected). The tool performs validation checks before allowing resolution: it verifies that the incident has been in "Monitoring" status for at least 5 minutes (to ensure the fix has stabilized), checks that all related alerts have been acknowledged, and confirms that the affected service has recovered (by checking service health metrics). The tool provides an incident resolution checklist: root cause identified? Fix validated? Monitoring confirmed? Notification sent? Preventive actions documented? This ensures nothing is missed during the resolution process. If the incident resolution is a workaround (temporary fix) rather than a permanent fix, the tool creates a linked "Problem" ticket for root cause investigation and long-term solution. The response includes: the resolution timestamp, the total duration of the incident, the SLA compliance status (on-time or missed), and a summary of the resolution details. For compliance and security, this operation triggers the incident closure workflow, sends notification to all stakeholders, generates the incident report for post-mortem review, and updates the system health status. After resolution, the incident is closed and no further updates are allowed (unless reopened). This tool is essential for closing incident management loops, ensuring issues are properly documented, and contributing to continuous improvement."""
)
resolve_incident.dependencies = ["get_incident_details"]

assign_incident_team = make_tool(
    name="assign_incident_team",
    server="incident-mcp",
    description="""Route, assign, or delegate an incident to a specific team, group, or individual for investigation and resolution. This is a critical operation for ensuring incidents are handled by the right expertise and reducing mean time to resolve (MTTR). The tool requires the incident ID from list_incidents and the team name, group name, or individual username you want to assign the incident to. Before assignment, the tool performs capability checks: it verifies that the team has the appropriate expertise for the affected service, checks that the team is available (not already overloaded with too many incidents), and ensures that the assignment aligns with the incident severity (P1 incidents go to on-call response teams). The tool provides intelligent routing suggestions based on: service ownership mapping (which team owns which services), shift schedules (who is currently on-call), expertise matching (which team has the most relevant skills), and workload balance (distribute incidents evenly). The assignment response includes: the team name and assignees, the assignment timestamp, the expected response time, and any escalation paths if the incident is not resolved within SLA. The tool also handles reassignments if the first team cannot resolve the incident, automatically triggering escalation based on severity and time elapsed. For compliance, the tool maintains a detailed assignment history showing who was assigned, when, and by whom. This is essential for ensuring efficient incident response, proper routing of issues, and accountability in the incident management process."""
)
assign_incident_team.dependencies = ["get_incident_details"]

list_incident_comments = make_tool(
    name="list_incident_comments",
    server="incident-mcp",
    description="""Retrieve and display the complete history of all comments, updates, annotations, and communications made on a specific incident ticket. This provides the full conversation and investigation log for the incident. The tool requires the incident ID from list_incidents. The response returns a chronological list of every comment added to the incident, each with: the author's username, the timestamp of the comment, the full comment content (including any formatted text, code blocks, or attachments), whether the comment is internal (visible only to the team) or external (visible to the customer), and the comment type (status update, investigation note, resolution note, or customer communication). The tool also shows which comments contain attachments or links to logs, screenshots, or configuration files. For each comment, it provides metadata: the comment ID, whether it has been edited, and the edit history (who edited what and when). The tool allows filtering by time range, comment type, or author. It also provides a summary: total number of comments, the time between the first and last comment, the average response time between comments, and the most active participants. This tool is essential for understanding the investigation flow, seeing what actions were tried and their results, and providing context for post-incident reviews. It is also useful for ensuring that all stakeholders have visibility into incident progress and for identifying gaps in communication during the incident."""
)
list_incident_comments.dependencies = ["get_incident_details"]

add_incident_comment = make_tool(
    name="add_incident_comment",
    server="incident-mcp",
    description="""Add, post, or append a new comment, update, or annotation to an incident ticket to provide additional information, investigation findings, status updates, or resolution details. This is the primary communication channel during an incident investigation. The tool requires the incident ID from list_incidents and the comment content you want to add. The comment can be plain text, formatted text (using markdown or rich text), or include attachments (logs, screenshots, configuration files). You must specify the visibility: internal (for team-only communication) or external (for customer-facing updates). The tool performs validation: it ensures the incident exists, checks that the user has permission to comment, and validates that the comment content meets length and formatting requirements. The tool provides intelligent suggestions for comments based on the incident context: if you are updating status, it suggests including the new status and reason; if you are adding investigation findings, it suggests including affected systems, symptoms, and possible causes. For each comment, the tool automatically adds metadata: timestamp, author, and the incident state at the time of the comment. The tool also supports mentions (@username) to notify specific individuals or teams. After adding the comment, it triggers notifications to all assigned team members and watchers, ensuring everyone stays informed. This is essential for maintaining communication during incidents, sharing investigation findings, coordinating resolution efforts, and documenting the incident history for post-mortem analysis."""
)
add_incident_comment.dependencies = ["get_incident_details"]

get_incident_timeline = make_tool(
    name="get_incident_timeline",
    server="incident-mcp",
    description="""Generate and retrieve a comprehensive chronological timeline of all events, actions, and updates that occurred during the lifecycle of a specific incident. This provides a complete narrative of how the incident unfolded from creation to resolution. The tool requires the incident ID from list_incidents. The response is a detailed timeline containing every event in order: incident creation (with timestamp and initial severity), each status change (New → Investigating → In-Progress → Monitoring → Resolved), every assignment (who was assigned and when), every comment (timestamp and author), every escalation (when it was escalated and to whom), every alert that triggered (with timestamp and alert source), every action taken (such as service restarts, configuration changes, or rollbacks), and every external event (customer reports, monitoring alerts, or infrastructure changes). For each event, the timeline includes: the exact timestamp, the event type (StatusChange, Assignment, Comment, Escalation, Alert, Action), the actor who performed the action (username or system), a detailed description of the event, and any associated metadata. The tool calculates important metrics from the timeline: time to first response (from creation to first human action), time to investigation start (from creation to Investigation status), time to resolution (from creation to Resolved status), and the total incident duration. It also identifies gaps in activity where no action was taken for extended periods. The timeline is presented in both a human-readable format and a structured JSON format for further analysis. This tool is essential for post-incident reviews (post-mortems), root cause analysis, understanding the incident handling performance, and identifying areas for process improvement. It is also useful for compliance audits and demonstrating that incidents were properly handled and documented."""
)
get_incident_timeline.dependencies = ["get_incident_details"]

escalate_incident = make_tool(
    name="escalate_incident",
    server="incident-mcp",
    description="""Escalate, elevate, or raise the priority or severity of an incident to the next management level when the current team cannot resolve it, more resources are needed, or the impact is more severe than initially assessed. This is a critical tool for ensuring that incidents are addressed with appropriate urgency and resources. The tool requires the incident ID from list_incidents, the reason for escalation (why escalation is needed), and optionally the new severity level or priority. Before escalation, the tool performs an assessment: it checks the current severity, the time elapsed since creation, the number of reassignments, and the current response status. It also evaluates whether escalation is actually necessary (based on severity, time elapsed, and SLA breach risk) to prevent unnecessary escalations. The tool provides escalation recommendations: if a P3 incident has been unresolved for 2 hours, it recommends escalating to P2; if a P2 incident has been unresolved for 1 hour, it recommends escalating to the next tier. The escalation process includes: automatically notifying higher-tier management or leadership, increasing the visibility of the incident, assigning additional resources if needed, and triggering a war room or bridge call. The response includes: the escalation level (Tier 2, Tier 3, Executive), the new severity or priority (if changed), the new assignees, and the timestamp of escalation. For compliance, every escalation is logged with the reason, who performed the escalation, and the approval timestamp. The tool also updates the incident priority based on new information and recalculates the SLA target. This is essential for preventing incidents from being ignored or taking too long to resolve, ensuring appropriate management attention for critical issues, and meeting SLA commitments."""
)
escalate_incident.dependencies = ["get_incident_details"]

INCIDENT_TOOLS.extend([
    list_incidents,
    get_incident_details,
    create_incident,
    update_incident_status,
    resolve_incident,
    assign_incident_team,
    list_incident_comments,
    add_incident_comment,
    get_incident_timeline,
    escalate_incident
])


# ═══════════════════════════════════════════════════════════════
# DOMAIN 4: CI/CD PIPELINES (10 tools with VERY LONG descriptions)
# ═══════════════════════════════════════════════════════════════

CICD_TOOLS = []

list_pipelines = make_tool(
    name="list_pipelines",
    server="cicd-mcp",
    description="""Display a comprehensive list of all CI/CD (Continuous Integration/Continuous Delivery) pipelines configured in your organization's DevOps platform. This includes pipelines from Jenkins, GitHub Actions, GitLab CI, CircleCI, AWS CodePipeline, or any other CI/CD system. The response provides detailed metadata for each pipeline: the pipeline name, unique identifier, description, repository source (GitHub, GitLab, Bitbucket, or internal Git), repository URL, the branch that triggers the pipeline (main, develop, feature/*), and the pipeline type (build, test, deploy, or multi-stage). The tool also shows the current status of each pipeline (passing, failing, disabled, or running), the last run timestamp, the last success timestamp, and the average build duration. For organizational governance, it shows: the pipeline owner, team association, creation date, last modification date, and the number of runs in the last 30 days. The tool identifies pipelines that have been failing frequently (success rate below 80%), pipelines that haven't been run recently (over 30 days), and pipelines with increasing build duration (performance degradation). It also shows the number of stages in each pipeline, the number of jobs per stage, and the overall complexity score. The response is paginated and can be filtered by repository, branch, status, owner, or team. This is the essential starting point for any CI/CD operation such as triggering builds, investigating failures, or managing pipeline configurations."""
)

get_pipeline_details = make_tool(
    name="get_pipeline_details",
    server="cicd-mcp",
    description="""Fetch extremely detailed information and comprehensive configuration about a specific CI/CD pipeline, including all stages, jobs, steps, environment variables, and execution history. This tool requires the pipeline name obtained from list_pipelines. The response provides a complete overview of the pipeline including: pipeline structure (the sequence of stages and their dependencies), each stage with its jobs, and each job with its steps (the actual commands or actions executed). For each stage, it shows: the stage name, the stage type (build, test, deploy, approval, or custom), the execution order, and the dependencies on other stages. For each job within a stage, it shows: the job name, the runner or agent type (Linux, Windows, macOS, or container), the resource requirements (CPU, memory, disk), the timeout in seconds, and the number of parallel executions. For each step, it shows the actual commands or actions being executed, including any environment variables, secrets, or artifacts being consumed or produced. The tool also provides comprehensive execution history: total number of runs, success rate percentage, average duration, maximum duration, minimum duration, and trend analysis (showing whether the pipeline performance is improving or degrading over time). It shows test coverage trends, artifact sizes, and deployment frequency. The tool identifies performance bottlenecks: the slowest stages and jobs, steps that frequently timeout or fail, and resource constraints. For dependencies, it shows what other pipelines this pipeline depends on (upstream) and what depends on this pipeline (downstream). This detailed view is essential before triggering builds, troubleshooting failures, optimizing performance, or making configuration changes to the pipeline."""
)
get_pipeline_details.dependencies = ["list_pipelines"]

trigger_pipeline = make_tool(
    name="trigger_pipeline",
    server="cicd-mcp",
    description="""Manually initiate, start, or execute a CI/CD pipeline run to build, test, or deploy a specific version of your code. This is a critical operation for deploying new features, testing changes, or performing emergency hotfixes outside the automated schedule. The tool requires the pipeline name from list_pipelines and the branch name (or commit SHA) you want to build from. You can optionally specify: environment variables to override (for specific configuration), tags to identify the run (for traceability), and a reason for the manual trigger (for audit purposes). The tool performs validation checks: it verifies that the pipeline exists, checks that the branch exists, ensures that there are no conflicting or running pipelines for the same branch, and validates that the pipeline is in a runnable state (not disabled). It provides a pre-trigger impact assessment: the estimated time to completion, the resources that will be consumed, and the services that will be affected (if this is a deployment pipeline). The response includes: the unique build ID or run ID for this execution, the start timestamp, the pipeline URL for monitoring, and the list of stages that will be executed. The tool also provides health checks before starting: if the previous run failed, it shows the failure reason and suggests fixes; if the branch hasn't been built recently, it warns about potential merge conflicts. For compliance, every manual trigger is logged with the user ID, timestamp, branch name, and reason. After triggering, the pipeline begins executing immediately (or is queued for execution). This is essential for on-demand builds, emergency fixes, testing new features, and production deployments."""
)
trigger_pipeline.dependencies = ["list_pipelines"]

cancel_pipeline_run = make_tool(
    name="cancel_pipeline_run",
    server="cicd-mcp",
    description="""Stop, abort, or cancel a currently running CI/CD pipeline execution to halt all ongoing build, test, or deployment activities. This is a critical emergency operation used when a pipeline is stuck, running excessively long, producing incorrect results, or deploying problematic changes. The tool requires the build ID or run ID obtained from trigger_pipeline or get_pipeline_details. Before cancellation, the tool performs an impact assessment: it checks which stages are currently running, what actions are being performed, whether there are any critical operations (like database migrations) that shouldn't be interrupted, and estimates the resources that will be freed. It provides a warning if the pipeline is in the final deployment stage, as this might leave the environment in an inconsistent state. The cancellation process: first attempts a graceful termination (sending a SIGTERM), waits for up to 60 seconds, then performs a forced termination (SIGKILL) if necessary. The response includes: the cancellation status, the stage that was being executed when cancelled, the timestamp of cancellation, and the number of jobs that were stopped. The tool also triggers notifications to all watchers and the pipeline owner about the cancellation. After cancellation, the pipeline is marked as "Cancelled" and the status is updated. For compliance, every cancellation is logged with the user ID, timestamp, reason (provided by the user), and the last completed stage. This is essential for responding quickly to pipeline failures, freeing up resources, and preventing bad deployments from reaching production."""
)
cancel_pipeline_run.dependencies = ["get_pipeline_details"]

get_build_logs = make_tool(
    name="get_build_logs",
    server="cicd-mcp",
    description="""Retrieve, stream, or download the complete build log output from a specific CI/CD pipeline run for debugging, troubleshooting, or audit purposes. This is the primary tool for investigating build failures or performance issues. The tool requires the build ID or run ID from trigger_pipeline or get_pipeline_details. The response provides the full console output from all stages, jobs, and steps in the pipeline execution, preserving the original formatting, colors, and timestamps. The logs are organized by stage and job, making it easy to focus on specific parts of the build. The tool provides the ability to filter the logs: by stage (show only build stage logs), by job (show only test job logs), by severity (show only errors), or by time range (show logs from the last 5 minutes). It also supports searching within the logs for specific strings, error codes, or patterns. The tool enhances the logs with additional context: it annotates key events (status changes, command outputs, error messages), highlights errors and warnings in red, and provides timestamps with timezone information. For each error, it provides guidance on common fixes and links to documentation. The response includes: total lines of log output, the size of the logs in KB, the time range covered, and the number of errors and warnings found. The tool also provides a summary of the most common errors or warnings, making it easier to identify the root cause. This is essential for debugging build failures, understanding why tests are failing, and improving pipeline performance by identifying bottlenecks or resource constraints."""
)
get_build_logs.dependencies = ["get_pipeline_details"]

deploy_to_staging = make_tool(
    name="deploy_to_staging",
    server="cicd-mcp",
    description="""Deploy, release, or promote the latest successful build artifact to the staging or pre-production environment for final integration testing, user acceptance testing, and validation before production release. This is a critical step in the deployment pipeline that simulates the production environment. The tool requires the pipeline name from list_pipelines and optionally the specific build number or artifact version to deploy (if not specified, it uses the latest successful build). Before deployment, the tool performs comprehensive validation checks: it verifies that the build exists and is successful, checks that the artifact is available in the artifact repository, validates that the staging environment is healthy (no active incidents), confirms that all required infrastructure is available, and ensures that the deployment configuration is valid. It provides a detailed deployment impact assessment: the services that will be updated, the downtime or rolling update strategy to be used, the number of instances affected, and the estimated deployment duration. The deployment process: creates a deployment plan, performs a blue-green or canary deployment depending on configuration, runs post-deployment health checks (smoke tests, health checks), and validates that the deployment was successful. The response includes: the deployment ID, the deployment timestamp, the target environment (staging), the build version deployed, the deployment status (successful, failed, or in-progress), and the list of services that were updated. The tool also performs automated rollback if critical health checks fail, and provides the rollback details. This is essential for testing changes in a controlled environment, catching issues before production, and ensuring release quality."""
)
deploy_to_staging.dependencies = ["list_pipelines"]

deploy_to_production = make_tool(
    name="deploy_to_production",
    server="cicd-mcp",
    description="""Deploy, release, or promote a build artifact to the production environment, making it available to end users. This is the highest-risk operation in the CI/CD pipeline and requires careful validation, approval, and monitoring. The tool requires the pipeline name from list_pipelines and explicit confirmation (confirm=true) acknowledging the risk. You can optionally specify the build number or artifact version to deploy (default: use the version currently in staging that passed validation). Before deployment, the tool performs extensive validation: it verifies that the build has successfully passed staging tests, checks that the production environment is healthy (no ongoing incidents), validates that all compliance checks are passed (security scanning, code reviews), confirms that the deployment window is within the allowed maintenance schedule, and ensures that the SRE team is available. The tool provides a comprehensive risk assessment: the number of services being updated, the number of users affected, the expected downtime (if any), the rollback strategy, and the estimated deployment duration. It also shows the deployment history: the last 10 deployments, their success rate, and the average rollback rate. The deployment process: creates a detailed deployment plan with sequential stages, executes a canary or blue-green deployment with gradual traffic shifting, runs automated canary analysis (comparing metrics with previous version), and performs health checks after each stage. The response includes: the deployment ID, timestamp, target environment (production), build version, deployment status (successful, failed, or in-progress), the rollback plan (pre-generated), and the monitoring dashboard URL. For critical applications, the tool also generates a deployment runbook with step-by-step instructions. This is the final and most critical step in the release process and should be performed with extreme caution and proper approvals."""
)
deploy_to_production.dependencies = ["deploy_to_staging"]

rollback_deployment = make_tool(
    name="rollback_deployment",
    server="cicd-mcp",
    description="""Revert, undo, or rollback a production deployment to a previous stable version when a newly deployed version introduces critical issues, regression bugs, or performance degradation. This is an emergency operation for quickly restoring service when a deployment goes wrong. The tool requires the pipeline name from list_pipelines and either the target version to rollback to (specific build number) or the number of versions to revert (rollback to previous 2 versions). Before rollback, the tool performs assessment: it identifies the target version (the last known stable version), checks that the target version artifacts are available, validates that the target version is compatible with the current database schema, and confirms that the rollback is possible (no irreversible data migrations). The tool provides a rollback impact assessment: the services that will be reverted, the expected duration, the potential data loss (if any), and the time since the target version was deployed. It also shows the differences between current and target versions, making it clear what fixes or features will be lost. The rollback process: gracefully drains traffic from the current version, scales down the current version, scales up the target version, runs health checks, and re-routes traffic. The tool provides real-time rollback monitoring: progress updates, health check results, and any issues encountered. The response includes: the rollback ID, timestamp, the old version, the new version (target), the rollback duration, and the rollback status. For compliance, this operation is logged with the user ID, timestamp, reason (provided by the user), and version details. After rollback, the environment should be stable again. This is essential for quickly recovering from bad deployments and maintaining service reliability."""
)
rollback_deployment.dependencies = ["list_pipelines"]

list_build_artifacts = make_tool(
    name="list_build_artifacts",
    server="cicd-mcp",
    description="""Display and enumerate all build artifacts (JAR files, Docker images, executables, configuration files, or any other deployable assets) generated by a specific CI/CD pipeline. This tool is essential for understanding what assets are available for deployment. The tool requires the pipeline name from list_pipelines. The response provides detailed metadata for each artifact: the artifact name, type (application binary, Docker image, configuration file, test report, or other), size in MB or GB, storage location (S3 bucket, artifact repository, container registry), download URL (pre-signed or authenticated), creation timestamp, and the build number or version it was generated from. For Docker images, it shows: image tag, repository URL, digest, layer count, and security scan results (vulnerabilities found). For JAR files, it shows: the file version, checksum, dependencies, and Java version required. The tool also provides usage information: how many times the artifact has been downloaded or deployed, which environments it has been deployed to, and the current status (available, archived, or deleted). The artifacts are organized by build date, with the newest first. The tool allows filtering by artifact type, size, or creation date range. It also identifies artifacts that are candidates for cleanup: artifacts never deployed, artifacts older than 90 days, or duplicate artifacts. This is essential for understanding what is available to deploy, tracking artifact usage, and managing artifact retention policies for cost optimization."""
)
list_build_artifacts.dependencies = ["get_pipeline_details"]

get_test_results = make_tool(
    name="get_test_results",
    server="cicd-mcp",
    description="""Retrieve, analyze, and display comprehensive test results from a CI/CD pipeline run, including unit tests, integration tests, end-to-end tests, performance tests, and security tests. This is essential for quality assurance, identifying regressions, and maintaining code quality. The tool requires the pipeline name from list_pipelines or the build ID from trigger_pipeline. The response provides detailed test results: total number of tests, number passed, number failed, number skipped, and duration. For each test, it shows: the test name, test class or file, test duration in milliseconds, test status (passed, failed, skipped, flaky), and failure details (stack trace, error message, and expected vs actual results). The tool categorizes tests by type: unit tests (verifying individual components), integration tests (verifying component interactions), end-to-end tests (verifying complete user journeys), performance tests (load testing, response times), and security tests (vulnerability scanning, SAST, DAST). For performance tests, it shows: average response time, 95th percentile, 99th percentile, throughput (requests per second), and resource utilization (CPU, memory). For security tests, it shows: number and severity of vulnerabilities found, affected components, and remediation steps. The tool also provides test coverage: line coverage percentage, branch coverage percentage, and method coverage percentage. It identifies test suites that are flaky (tests that fail intermittently), tests that are too slow (taking more than 5 seconds), and tests that haven't changed in a while. The response includes a test health summary: test pass rate over the last 10 builds, trending (improving or degrading), and suggestions for improvement. This is essential for quality assurance, debugging test failures, tracking test coverage, and ensuring that code changes don't introduce regressions."""
)
get_test_results.dependencies = ["get_pipeline_details"]

CICD_TOOLS.extend([
    list_pipelines,
    get_pipeline_details,
    trigger_pipeline,
    cancel_pipeline_run,
    get_build_logs,
    deploy_to_staging,
    deploy_to_production,
    rollback_deployment,
    list_build_artifacts,
    get_test_results
])


# ═══════════════════════════════════════════════════════════════
# DOMAIN 5: ANALYTICS & REPORTING (10 tools with VERY LONG descriptions)
# ═══════════════════════════════════════════════════════════════

ANALYTICS_TOOLS = []

list_reports = make_tool(
    name="list_reports",
    server="analytics-mcp",
    description="""Display a comprehensive catalog of all analytical reports, dashboards, and data visualizations available in your business intelligence platform (such as Tableau, Power BI, Looker, or Metabase). This includes operational reports (daily/weekly metrics), executive reports (KPI dashboards), and ad-hoc query reports. The response provides detailed metadata for each report: the report name, unique identifier, report type (operational, executive, ad-hoc, or custom), category or folder location, creation timestamp, last modified timestamp, and the owner or creator. The tool also shows the data sources used by each report: the databases, tables, or APIs that the report queries, the frequency of data refresh (real-time, hourly, daily, weekly), and the last refresh timestamp. For organizational management, it shows: access permissions (who can view or edit), sharing status (public or private), and any scheduled deliveries. The tool identifies reports that are stale (not updated in the last 30 days), reports with high usage (frequently viewed or exported), and reports with performance issues (slow loading time over 10 seconds). The response is paginated and supports filtering by report type, data source, owner, or creation date. This is the essential starting point for any analytics operation such as running reports, creating dashboards, or exporting data for business decisions."""
)

get_report_details = make_tool(
    name="get_report_details",
    server="analytics-mcp",
    description="""Fetch comprehensive, deep-dive configuration details for a specific analytical report, including its data sources, query definitions, metrics, filters, and visualization settings. This tool requires the report name obtained from list_reports. The response provides an exhaustive breakdown of the report: the underlying data sources and connections (database names, tables, fields, and relationships), the complete query definition (SQL, MDX, or custom query language), any parameters or filters applied (date ranges, categories, values), the metrics or measures being calculated (sum, average, count, percentage, etc.), and the dimensions or groupings used (by region, by product, by month). The tool also shows the visualization configuration: the chart type (bar, line, pie, table, scatter), the axes mapping, color schemes, and any conditional formatting rules. For complex reports, it shows the calculated fields and derived measures with their formulas. The tool provides query optimization information: estimated execution time, data volume scanned, query complexity score, and performance recommendations. It also shows the dataset size (number of rows processed), the data freshness (last update timestamp), and the scheduled refresh timing. The tool identifies potential issues: queries that are too slow (over 30 seconds), queries that scan too much data (over 100GB), or queries with incorrect joins. This detailed information is essential before modifying reports, optimizing query performance, creating derivative reports, or migrating reports to new data sources."""
)
get_report_details.dependencies = ["list_reports"]

run_report = make_tool(
    name="run_report",
    server="analytics-mcp",
    description="""Execute, generate, or produce an analytical report with specified parameters, filters, and date ranges to retrieve the requested business intelligence data. This is the primary tool for accessing data-driven insights for decision-making. The tool requires the report name from list_reports and optional parameters: date range (start and end dates for the data), filters (specific values or categories to include or exclude), and output format (CSV, JSON, Excel, PDF, or HTML). Before execution, the tool performs validation: it verifies that the report exists, checks that the date range is valid (not in the future, not older than data retention), validates that the filters match the available fields, and confirms that the user has permission to run this report. The tool provides a cost and performance estimate: the estimated amount of data to scan, the expected execution time, and the resource utilization. The execution process: schedules the report for execution on the data warehouse (or runs it live if data volume is small), monitors the execution progress, and streams results back. The response includes: the report execution ID, the query status (completed, running, or failed), the number of rows returned, the data size in MB or GB, the execution duration in seconds, and the data in the requested output format. For large reports (over 100,000 rows), the tool suggests using pagination or exporting to a file. It also provides a summary of the results: key metrics, trends, and anomalies identified. This is essential for business intelligence, data analysis, operational reporting, and strategic decision-making."""
)
run_report.dependencies = ["get_report_details"]

create_dashboard = make_tool(
    name="create_dashboard",
    server="analytics-mcp",
    description="""Design, build, or create a new business intelligence dashboard that aggregates and visualizes multiple reports, charts, and metrics in a single, unified view for monitoring and decision-making. This is a comprehensive tool for creating executive dashboards, operational monitors, and analytics hubs. The tool requires: the dashboard name, description, and at least one report or metric to include. You can specify the dashboard layout: the number of panels (3x2, 4x3, custom), the panel arrangement (grid or free-form), and the panel sizes. For each panel, you must specify: the report name or metric from list_reports, the chart type (bar chart, line chart, pie chart, table, gauge, number, or map), the time range for the data (last 24 hours, last 7 days, last 30 days, custom), and the refresh interval (real-time, every 5 minutes, hourly, daily). The tool provides intelligent suggestions for dashboard layout based on the selected metrics: related metrics are grouped together, common dashboard patterns (executive summary, operational monitor, KPI dashboard), and best practices for visualization. It also provides a preview of the dashboard before creation. The response includes: the dashboard ID, the dashboard URL, the creation timestamp, the number of panels, and the sharing status. The dashboard is immediately available for viewing and can be shared with other users. The tool also supports importing existing dashboard templates from the library. This is essential for monitoring business performance, tracking key metrics in real-time, and providing visibility to stakeholders across the organization."""
)
create_dashboard.dependencies = ["list_reports"]

list_dashboards = make_tool(
    name="list_dashboards",
    server="analytics-mcp",
    description="""Display and enumerate all available dashboards in your analytics platform, providing a comprehensive catalog of business intelligence views, monitoring screens, and executive reporting surfaces. This helps you discover existing dashboards and understand what monitoring is already available. The response provides detailed metadata for each dashboard: dashboard name, unique ID, description, type (executive, operational, departmental, or custom), owner or creator, creation timestamp, and last modified timestamp. The tool also shows: the number of panels or widgets on each dashboard, the primary metrics displayed, the refresh frequency, and the sharing status (private, team, company-wide, or public). For organizational management, it shows: viewer counts (how many people use each dashboard), the average time spent viewing the dashboard, and bookmark counts. The tool identifies dashboards that are popular (high usage), dashboards that are stale (not viewed in the last 30 days), dashboards that are slow to load (over 5 seconds), and dashboards with outdated data. The response also includes tags and categories for easy filtering. This is essential for discovering existing dashboards before creating new ones, understanding what monitoring is already available, and sharing knowledge across teams."""
)

export_report_data = make_tool(
    name="export_report_data",
    server="analytics-mcp",
    description="""Export the results or data from an analytical report to an external system or format for further analysis, integration with other tools, or archival purposes. This is essential for sharing data with stakeholders who don't have access to the analytics platform. The tool requires the report name from list_reports and the desired export format: CSV (comma-separated for Excel), JSON (structured data for APIs), Excel (with formatting), PDF (for printing or sharing), or HTML (for web display). You can optionally specify: the date range for the data, any filters to apply, and the pagination settings (if the data is large). The tool provides the export quality options: full data export (all rows), summarized data (aggregated), or raw data (unprocessed). Before export, it validates the data volume: if the export exceeds 1GB, it suggests splitting into multiple files; if it exceeds 1 million rows, it recommends using compression. The export process: generates the data in the requested format, uploads to a temporary storage location, and provides a download URL (valid for 24 hours). The response includes: the export ID, the download URL, the file size in MB or GB, the number of rows exported, and the export timestamp. The tool also supports scheduled exports that can be emailed to stakeholders on a recurring basis (daily, weekly, monthly). This is essential for sharing insights, creating external reports, or feeding data into other business applications."""
)
export_report_data.dependencies = ["get_report_details"]

schedule_report = make_tool(
    name="schedule_report",
    server="analytics-mcp",
    description="""Create, configure, or enable an automated schedule for running a report at specific intervals (daily, weekly, monthly) and delivering the results to specified stakeholders. This is essential for automating business intelligence delivery and ensuring decision-makers have timely insights. The tool requires the report name from list_reports and the schedule details: frequency (daily, weekly, monthly, quarterly, or custom), delivery time (time of day), day of week or month for weekly/monthly schedules, and the list of recipients (email addresses or Slack channels). You can also specify: the delivery format (PDF, CSV, Excel, HTML), time zone for schedule execution, and optional filters to apply for each scheduled run (e.g., last month, this quarter). The tool performs validation: it verifies that the report exists and is runnable, checks that the schedule doesn't create overlapping runs (if report takes long to run), and confirms that recipients are valid email addresses. It provides an estimate of the impact: data volume expected at each run, estimated run time, and storage requirements. The response includes: the schedule ID, the schedule configuration (frequency, time, recipients), the next run timestamp, the start date of the schedule, and an estimated delivery time. The tool also supports pausing or disabling scheduled runs temporarily without deleting the schedule. For compliance, the schedule creation is logged with the creator's username and timestamp. This is essential for automating operational reporting, ensuring regular business intelligence delivery, and reducing manual reporting effort."""
)
schedule_report.dependencies = ["get_report_details"]

cancel_report_schedule = make_tool(
    name="cancel_report_schedule",
    server="analytics-mcp",
    description="""Stop, delete, or permanently remove an existing scheduled report delivery to prevent future automated runs of a report. This is useful for decommissioning reports, stopping outdated schedules, or preventing unwanted report deliveries. The tool requires the schedule ID obtained from schedule_report or the report name from list_reports (if only one schedule exists for that report). Before cancellation, the tool validates: it confirms the schedule exists, checks if there are any pending runs (in queue or currently running), and asks for confirmation if this is the only schedule for an important report. It also provides impact assessment: the number of future deliveries that will be prevented (e.g., 52 weekly emails canceled), and the number of stakeholders affected. The response includes: the cancellation timestamp, the schedule ID that was removed, the report name, and a confirmation that no future runs will occur. The tool also offers the option to pause (temporarily disable) instead of delete (permanent removal). After cancellation, all scheduled runs are removed from the calendar, and recipients will no longer receive the report at the scheduled time. This is essential for maintaining clean automation workflows, reducing unwanted emails, and ensuring accurate reporting inventory."""
)
cancel_report_schedule.dependencies = ["schedule_report"]

get_analytics_metrics = make_tool(
    name="get_analytics_metrics",
    server="analytics-mcp",
    description="""Query, retrieve, or fetch specific business intelligence metrics, KPIs, or performance indicators directly from your analytics data warehouse. This is a powerful tool for ad-hoc data analysis and monitoring specific business metrics. The tool requires the metric name or the report name from list_reports to identify which metric you want. You must specify the date range (start and end timestamps) and any optional dimensions to group the metric by (region, product, department, user type, etc.). The response provides the metric values with a time-series format: each data point has a timestamp and the corresponding metric value. The tool also provides aggregated metrics: sum, average, maximum, minimum, 95th percentile, and standard deviation for the selected time range. For comparative analysis, it shows the week-over-week or month-over-month change, and the percentage change. The tool supports multiple metric types: revenue metrics (sales, bookings, renewals), operational metrics (uptime, response time, throughput), user metrics (active users, new signups, churn rate), and any custom metrics. It also identifies trends, anomalies, and seasonality in the data. The tool provides visualization suggestions: recommended chart types, highlighting of interesting patterns, and drill-down suggestions. This is essential for quick data queries, monitoring business performance, and supporting data-driven decision-making."""
)

share_dashboard = make_tool(
    name="share_dashboard",
    server="analytics-mcp",
    description="""Grant access, share, or publish a dashboard to other users, teams, or the entire organization to enable collaborative analytics and decision-making. This is essential for disseminating business intelligence across your organization. The tool requires the dashboard name from list_dashboards and the sharing details: the recipients (individual users, teams, or organization-wide), access level (view-only, edit, or admin), and optional expiration date for the sharing (if temporary). Before sharing, the tool performs validation: it verifies the dashboard exists, checks that the recipients are valid users or teams, validates that the access level is appropriate for the dashboard type, and ensures that sensitive data is not being over-shared (it checks for PII or financial data). The tool provides an impact assessment: the number of users who will get access, the data sensitivity level, and the expected usage increase. The sharing process: adds the recipients to the dashboard's access control list, sends email notifications to the recipients, and creates view-only links (if requested). The response includes: the sharing ID, the list of recipients, the access level granted, the sharing timestamp, and the expiration date (if set). The tool also supports generating a public sharing link that can be embedded in external sites or shared with external partners. For compliance, every sharing action is logged with the user ID, timestamp, recipients, and dashboard name. This is essential for fostering a data-driven culture, enabling team collaboration, and democratizing analytics across the organization."""
)
share_dashboard.dependencies = ["list_dashboards"]

ANALYTICS_TOOLS.extend([
    list_reports,
    get_report_details,
    run_report,
    create_dashboard,
    list_dashboards,
    export_report_data,
    schedule_report,
    cancel_report_schedule,
    get_analytics_metrics,
    share_dashboard
])


# ═══════════════════════════════════════════════════════════════
# COMBINE ALL TOOLS (50 total)
# ═══════════════════════════════════════════════════════════════

ALL_TOOLS = (
    MESSAGING_TOOLS +
    SECURITY_TOOLS +
    INCIDENT_TOOLS +
    CICD_TOOLS +
    ANALYTICS_TOOLS
)

# Build a map for dependency resolution
TOOL_MAP = {t.name: t for t in ALL_TOOLS}


# ═══════════════════════════════════════════════════════════════
# DEPENDENCY RESOLVER
# ═══════════════════════════════════════════════════════════════

def resolve_dependencies(selected_tools: List[ToolMetadata]) -> List[ToolMetadata]:
    """Recursively add all dependencies of the selected tools."""
    result = set()
    queue = list(selected_tools)
    while queue:
        tool = queue.pop()
        if tool.name in result:
            continue
        result.add(tool.name)
        for dep_name in getattr(tool, "dependencies", []):
            dep_tool = TOOL_MAP.get(dep_name)
            if dep_tool and dep_tool.name not in result:
                queue.append(dep_tool)
    return [TOOL_MAP[name] for name in result]


# ═══════════════════════════════════════════════════════════════
# TEST QUERIES (designed to match specific tools with large descriptions)
# ═══════════════════════════════════════════════════════════════

TEST_QUERIES = [
    # Query 1: Messaging - Should return list_message_queues, get_queue_details, send_message_to_queue
    """I need to see all my RabbitMQ queues and publish a new order processing message to the 'orders' queue with JSON payload containing customer_id, order_total, and shipping_address. I need to ensure the queue exists before publishing, so first list all queues then get details of the orders queue before sending the message.""",
    
    # Query 2: Messaging - Should return list_message_queues, receive_message_from_queue, delete_message_from_queue
    """Please consume the next message from the 'notifications' SQS queue, process it, and then delete it after successful processing. I need to receive the message first to get the receipt handle, and then after processing I can delete it to prevent it from being processed again.""",
    
    # Query 3: Security - Should return list_iam_users, list_iam_roles, assign_iam_role
    """Assign the 'S3FullAccess' IAM role to user 'john.doe' so they can manage S3 buckets and objects. First I need to check that the user exists and the role is available, then I can assign the role to grant the permissions.""",
    
    # Query 4: Security - Should return list_iam_users, add_ssh_key
    """Register a new SSH public key for developer 'alice.smith' so she can authenticate to EC2 instances using key-based authentication. I need to verify the user exists and then upload the SSH public key content for her.""",
    
    # Query 5: Incident - Should return list_incidents, get_incident_details, get_incident_timeline
    """Show me the complete timeline and all events for incident INC-2025-047 including all status changes, comments, assignments, and escalations from creation to resolution. I need to see the full history to understand what happened during this incident.""",
    
    # Query 6: Incident - Should return list_incidents, get_incident_details, resolve_incident
    """Close incident P1-234 as resolved with summary 'Fixed database connection timeout by increasing connection pool size from 100 to 500'. I need to get the incident details first to confirm it's ready for resolution, then resolve it with the summary.""",
    
    # Query 7: CI/CD - Should return list_pipelines, get_pipeline_details, get_build_logs, get_test_results
    """Get the build logs and test results from the failed 'backend-api' pipeline run #2345 to understand why the integration tests are failing in the test stage. I need to find the pipeline first, then get its details, then fetch the logs and test results to debug.""",
    
    # Query 8: Analytics - Should return list_reports, get_report_details, run_report
    """Run the 'Monthly Revenue by Region' report for January 2026 and show me the revenue breakdown for North America and Europe. First list the available reports, then get the details of the report, then run it with the specific date range and filters."""
]


# ═══════════════════════════════════════════════════════════════
# MAIN DEMO
# ═══════════════════════════════════════════════════════════════

async def main():
    print("=" * 80)
    print("  ToolR Demo — 50 Tools with EXTREMELY LONG Descriptions | max_tools=8")
    print("=" * 80)

    # Create router with max_tools=8
    router = ToolRouter(config=ToolRConfig(
        max_tools=8,
        max_tool_tokens=8000,  # Increased to handle large descriptions
    ))

    # Register tools
    print(f"\n[+] Registering {len(ALL_TOOLS)} tools across {len(set(t.server for t in ALL_TOOLS))} MCP servers...")
    start = time.perf_counter()
    router.register_tools(ALL_TOOLS)
    reg_time = (time.perf_counter() - start) * 1000
    print(f"    OK - Registered in {reg_time:.1f}ms")

    # Index
    print("\n[+] Building search index (embeddings + BM25)...")
    start = time.perf_counter()
    await router.index()
    idx_time = (time.perf_counter() - start) * 1000
    print(f"    OK - Indexed in {idx_time:.1f}ms")

    # Stats
    stats = router.get_stats()
    print(f"\n[*] Router Stats:")
    print(f"    Total tools:  {stats['total_tools']}")
    print(f"    Domains:      {', '.join(sorted(stats['domains']))}")
    print(f"    Entities:     {len(stats['entities'])} unique entities")
    deps_count = sum(1 for t in ALL_TOOLS if hasattr(t, "dependencies") and t.dependencies)
    print(f"    Tools with dependencies: {deps_count}")
    print(f"    Max tools per query: 8")

    # Run test queries
    print("\n" + "=" * 80)
    print("  RETRIEVAL RESULTS (max_tools=8)")
    print("=" * 80)

    total_tokens_if_all = sum(t.estimate_tokens() for t in ALL_TOOLS)

    # Track results for summary
    results = []

    for i, query in enumerate(TEST_QUERIES, 1):
        print(f"\n{'-' * 80}")
        print(f"  Query {i}: \"{query[:100]}...\"")
        print(f"{'-' * 80}")

        # 1. Initial retrieval
        initial_tools = await router.retrieve(query)
        metrics = router.last_metrics

        # 2. Expand dependencies
        expanded_tools = resolve_dependencies(initial_tools)
        added_tools = [t for t in expanded_tools if t not in initial_tools]

        print(f"\n  >> Initial selection ({len(initial_tools)} tools):")
        for tool in initial_tools:
            print(f"     * {tool.name:<35} [{tool.server}]")
            print(f"       {tool.description[:100]}...")

        if added_tools:
            print(f"\n  >> Added due to dependencies ({len(added_tools)} tools):")
            for tool in added_tools:
                required_by = [t.name for t in initial_tools if tool.name in getattr(t, "dependencies", [])]
                dep_str = f" (needed by {', '.join(required_by)})" if required_by else ""
                print(f"     + {tool.name:<35} [{tool.server}]{dep_str}")
                print(f"       {tool.description[:100]}...")

        print(f"\n  >> Final expanded set ({len(expanded_tools)} tools):")
        tool_names = [t.name for t in expanded_tools]
        print(f"     {', '.join(tool_names)}")

        print(f"\n  Pipeline:")
        print(f"     Available:      {metrics.tools_available}")
        print(f"     Retrieved:      {metrics.tools_retrieved_initial}")
        print(f"     After filter:   {metrics.tools_after_filter}")
        print(f"     Final (initial):{metrics.tools_final}")
        print(f"     Expanded:       {len(expanded_tools)}")
        print(f"     Latency:        {metrics.total_latency_ms:.1f}ms")
        print(f"     Tokens saved:   ~{metrics.estimated_tokens_saved}")

        # Check if expected tools were returned
        expected = {
            1: ["list_message_queues", "get_queue_details", "send_message_to_queue"],
            2: ["list_message_queues", "receive_message_from_queue", "delete_message_from_queue"],
            3: ["list_iam_users", "list_iam_roles", "assign_iam_role"],
            4: ["list_iam_users", "add_ssh_key"],
            5: ["list_incidents", "get_incident_details", "get_incident_timeline"],
            6: ["list_incidents", "get_incident_details", "resolve_incident"],
            7: ["list_pipelines", "get_pipeline_details", "get_build_logs", "get_test_results"],
            8: ["list_reports", "get_report_details", "run_report"]
        }
        
        expected_for_query = expected.get(i, [])
        found = [t for t in expected_for_query if t in tool_names]
        missing = [t for t in expected_for_query if t not in tool_names]
        
        print(f"\n  >> Expected tools: {', '.join(expected_for_query)}")
        if missing:
            print(f"     ⚠️  MISSING: {', '.join(missing)}")
        else:
            print(f"     ✅ All expected tools found!")
        
        results.append({
            "query": i,
            "found": found,
            "missing": missing,
            "total_expected": len(expected_for_query),
            "total_found": len(found)
        })

    # Summary
    print("\n" + "=" * 80)
    print("  SUMMARY")
    print("=" * 80)
    print(f"\n  Total tools registered:   {len(ALL_TOOLS)}")
    print(f"  Tokens if ALL sent:       ~{total_tokens_if_all}")
    print(f"  Tools returned per query: <=8 (expanded with dependencies)")
    print(f"  Context reduction:        ~{(1 - 8/len(ALL_TOOLS))*100:.0f}%+")
    print()

    # Success rate
    total_expected = sum(r["total_expected"] for r in results)
    total_found = sum(r["total_found"] for r in results)
    success_rate = (total_found / total_expected * 100) if total_expected > 0 else 0
    
    print("=" * 80)
    print("  RETRIEVAL SUCCESS RATE")
    print("=" * 80)
    for r in results:
        status = "✅" if not r["missing"] else "⚠️"
        print(f"  {status} Query {r['query']}: {r['total_found']}/{r['total_expected']} tools found")
        if r["missing"]:
            print(f"     Missing: {', '.join(r['missing'])}")
    
    print(f"\n  OVERALL SUCCESS RATE: {success_rate:.1f}% ({total_found}/{total_expected})")
    
    if success_rate >= 90:
        print("  ✅ PASS — Excellent retrieval accuracy with large descriptions!")
    elif success_rate >= 70:
        print("  ⚠️ PARTIAL — Some tools missing, consider improving descriptions")
    else:
        print("  ❌ FAIL — Many tools missing, need better descriptions")
    print()

    # Interactive mode
    print("=" * 80)
    print("  INTERACTIVE MODE -- Type your own queries (type 'quit' to exit)")
    print("=" * 80)

    while True:
        try:
            query = input("\n> Your query: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not query or query.lower() in ("quit", "exit", "q"):
            print("\nBye!")
            break

        initial_tools = await router.retrieve(query)
        metrics = router.last_metrics
        expanded_tools = resolve_dependencies(initial_tools)
        added = [t for t in expanded_tools if t not in initial_tools]

        print(f"\n  >> Initial: {len(initial_tools)} tools, expanded to {len(expanded_tools)}")
        if added:
            print(f"     Added dependencies: {', '.join(t.name for t in added)}")
        for tool in expanded_tools:
            print(f"     * {tool.name:<35} [{tool.server}]")
            print(f"       {tool.description[:100]}...")
        print(f"\n  Latency: {metrics.total_latency_ms:.1f}ms | Tokens saved: ~{metrics.estimated_tokens_saved}")


if __name__ == "__main__":
    asyncio.run(main())
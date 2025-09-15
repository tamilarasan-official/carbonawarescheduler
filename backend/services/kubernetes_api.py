"""
Kubernetes Service for multi-cloud orchestration
"""
import os
import logging
import yaml
from datetime import datetime
from typing import Dict, List, Optional
from kubernetes import client, config
from kubernetes.client.rest import ApiException

logger = logging.getLogger(__name__)

class KubernetesService:
    """Service for managing Kubernetes deployments across multiple cloud regions"""
    
    def __init__(self):
        self.kubeconfig_path = os.getenv('KUBECONFIG_PATH')
        self.contexts = self._load_kube_contexts()
        self.api_instances = {}
        
        # Initialize Kubernetes clients for each context
        self._initialize_clients()
    
    def _load_kube_contexts(self) -> Dict[str, str]:
        """Load available Kubernetes contexts from kubeconfig"""
        try:
            if self.kubeconfig_path:
                config.load_kube_config(config_file=self.kubeconfig_path)
            else:
                config.load_kube_config()
            
            # Get available contexts
            contexts, active_context = config.list_kube_config_contexts()
            
            context_map = {}
            for context in contexts:
                context_map[context['name']] = context['context']['cluster']
            
            return context_map
            
        except Exception as e:
            logger.error(f"Error loading kubeconfig: {str(e)}")
            return {}
    
    def _initialize_clients(self):
        """Initialize Kubernetes API clients for each context"""
        for context_name in self.contexts.keys():
            try:
                # Load configuration for specific context
                config.load_kube_config(context=context_name)
                
                # Create API instances
                self.api_instances[context_name] = {
                    'apps_v1': client.AppsV1Api(),
                    'batch_v1': client.BatchV1Api(),
                    'core_v1': client.CoreV1Api(),
                    'custom_objects': client.CustomObjectsApi()
                }
                
                logger.info(f"Initialized Kubernetes client for context: {context_name}")
                
            except Exception as e:
                logger.error(f"Error initializing client for context {context_name}: {str(e)}")
    
    def deploy_job(self, job, region: str) -> Dict:
        """Deploy a job to a specific region"""
        try:
            context_name = self._get_context_for_region(region)
            if not context_name:
                return {
                    'success': False,
                    'error': f"No Kubernetes context found for region: {region}"
                }
            
            api_client = self.api_instances.get(context_name)
            if not api_client:
                return {
                    'success': False,
                    'error': f"No API client found for context: {context_name}"
                }
            
            # Create job manifest
            job_manifest = self._create_job_manifest(job, region)
            
            # Deploy job
            batch_api = api_client['batch_v1']
            response = batch_api.create_namespaced_job(
                namespace=job.k8s_namespace or 'default',
                body=job_manifest
            )
            
            job_name = response.metadata.name
            
            logger.info(f"Deployed job {job.name} to region {region} with K8s name: {job_name}")
            
            return {
                'success': True,
                'job_name': job_name,
                'namespace': job.k8s_namespace or 'default',
                'context': context_name
            }
            
        except ApiException as e:
            logger.error(f"Kubernetes API error deploying job {job.name}: {str(e)}")
            return {
                'success': False,
                'error': f"Kubernetes API error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Error deploying job {job.name} to region {region}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _create_job_manifest(self, job, region: str) -> Dict:
        """Create Kubernetes job manifest"""
        job_name = f"carbon-job-{job.id}-{int(datetime.utcnow().timestamp())}"
        
        # Calculate resource requirements
        cpu_cores = f"{job.cpu_cores}"
        memory_gb = f"{job.memory_gb}Gi"
        
        # Create job manifest
        manifest = {
            "apiVersion": "batch/v1",
            "kind": "Job",
            "metadata": {
                "name": job_name,
                "namespace": job.k8s_namespace or "default",
                "labels": {
                    "app": "carbon-scheduler",
                    "job-id": str(job.id),
                    "region": region,
                    "carbon-aware": "true"
                },
                "annotations": {
                    "carbon-scheduler/job-name": job.name,
                    "carbon-scheduler/priority": job.priority.value if job.priority else "medium",
                    "carbon-scheduler/scheduled-at": datetime.utcnow().isoformat()
                }
            },
            "spec": {
                "ttlSecondsAfterFinished": 3600,  # Clean up after 1 hour
                "backoffLimit": 3,
                "activeDeadlineSeconds": int((job.deadline - datetime.utcnow()).total_seconds()) if job.deadline else None,
                "template": {
                    "metadata": {
                        "labels": {
                            "app": "carbon-scheduler",
                            "job-id": str(job.id),
                            "region": region
                        }
                    },
                    "spec": {
                        "restartPolicy": "Never",
                        "containers": [
                            {
                                "name": "carbon-job",
                                "image": job.constraints.get('image', 'busybox:latest'),
                                "command": job.constraints.get('command', ['sleep', '3600']),
                                "resources": {
                                    "requests": {
                                        "cpu": cpu_cores,
                                        "memory": memory_gb
                                    },
                                    "limits": {
                                        "cpu": cpu_cores,
                                        "memory": memory_gb
                                    }
                                },
                                "env": [
                                    {
                                        "name": "JOB_ID",
                                        "value": str(job.id)
                                    },
                                    {
                                        "name": "JOB_NAME",
                                        "value": job.name
                                    },
                                    {
                                        "name": "REGION",
                                        "value": region
                                    },
                                    {
                                        "name": "CARBON_AWARE",
                                        "value": "true"
                                    }
                                ]
                            }
                        ],
                        "nodeSelector": self._get_node_selector(region),
                        "tolerations": self._get_tolerations(region),
                        "affinity": self._get_affinity(region)
                    }
                }
            }
        }
        
        # Add storage if required
        if job.storage_gb and job.storage_gb > 0:
            manifest["spec"]["template"]["spec"]["containers"][0]["volumeMounts"] = [
                {
                    "name": "storage",
                    "mountPath": "/data"
                }
            ]
            manifest["spec"]["template"]["spec"]["volumes"] = [
                {
                    "name": "storage",
                    "emptyDir": {
                        "sizeLimit": f"{job.storage_gb}Gi"
                    }
                }
            ]
        
        return manifest
    
    def _get_node_selector(self, region: str) -> Dict:
        """Get node selector for region-specific deployment"""
        # Map regions to node labels
        region_labels = {
            'us-east-1': {'region': 'us-east-1', 'cloud': 'aws'},
            'us-west-2': {'region': 'us-west-2', 'cloud': 'aws'},
            'us-west-1': {'region': 'us-west-1', 'cloud': 'aws'},
            'eu-west-1': {'region': 'eu-west-1', 'cloud': 'aws'},
            'eu-central-1': {'region': 'eu-central-1', 'cloud': 'aws'},
            'ap-southeast-1': {'region': 'ap-southeast-1', 'cloud': 'aws'},
            'gcp-us-central1': {'region': 'us-central1', 'cloud': 'gcp'},
            'gcp-europe-west1': {'region': 'europe-west1', 'cloud': 'gcp'},
            'azure-eastus': {'region': 'eastus', 'cloud': 'azure'},
            'azure-westeurope': {'region': 'westeurope', 'cloud': 'azure'}
        }
        
        return region_labels.get(region, {})
    
    def _get_tolerations(self, region: str) -> List[Dict]:
        """Get tolerations for region-specific deployment"""
        # Add tolerations for spot instances or special node types
        return [
            {
                "key": "carbon-aware",
                "operator": "Equal",
                "value": "true",
                "effect": "NoSchedule"
            }
        ]
    
    def _get_affinity(self, region: str) -> Dict:
        """Get affinity rules for region-specific deployment"""
        return {
            "nodeAffinity": {
                "requiredDuringSchedulingIgnoredDuringExecution": {
                    "nodeSelectorTerms": [
                        {
                            "matchExpressions": [
                                {
                                    "key": "region",
                                    "operator": "In",
                                    "values": [region]
                                }
                            ]
                        }
                    ]
                }
            }
        }
    
    def get_job_status(self, job_name: str, region: str = None) -> Optional[Dict]:
        """Get status of a Kubernetes job"""
        try:
            if region:
                context_name = self._get_context_for_region(region)
                if not context_name:
                    return None
                
                api_client = self.api_instances.get(context_name)
                if not api_client:
                    return None
                
                batch_api = api_client['batch_v1']
                job = batch_api.read_namespaced_job(
                    name=job_name,
                    namespace='default'
                )
                
                return self._parse_job_status(job)
            else:
                # Search across all contexts
                for context_name, api_client in self.api_instances.items():
                    try:
                        batch_api = api_client['batch_v1']
                        job = batch_api.read_namespaced_job(
                            name=job_name,
                            namespace='default'
                        )
                        return self._parse_job_status(job)
                    except ApiException:
                        continue
                
                return None
                
        except Exception as e:
            logger.error(f"Error getting job status for {job_name}: {str(e)}")
            return None
    
    def _parse_job_status(self, job) -> Dict:
        """Parse Kubernetes job status"""
        status = job.status
        
        if status.succeeded:
            return {
                'status': 'completed',
                'completion_time': status.completion_time.isoformat() if status.completion_time else None,
                'succeeded': status.succeeded
            }
        elif status.failed:
            return {
                'status': 'failed',
                'failed': status.failed,
                'conditions': [c.to_dict() for c in status.conditions] if status.conditions else []
            }
        elif status.active:
            return {
                'status': 'running',
                'active': status.active,
                'start_time': status.start_time.isoformat() if status.start_time else None
            }
        else:
            return {
                'status': 'pending',
                'active': status.active or 0
            }
    
    def cancel_job(self, job_name: str, region: str = None) -> bool:
        """Cancel a running Kubernetes job"""
        try:
            if region:
                context_name = self._get_context_for_region(region)
                if not context_name:
                    return False
                
                api_client = self.api_instances.get(context_name)
                if not api_client:
                    return False
                
                batch_api = api_client['batch_v1']
                batch_api.delete_namespaced_job(
                    name=job_name,
                    namespace='default'
                )
                
                return True
            else:
                # Search across all contexts
                for context_name, api_client in self.api_instances.items():
                    try:
                        batch_api = api_client['batch_v1']
                        batch_api.delete_namespaced_job(
                            name=job_name,
                            namespace='default'
                        )
                        return True
                    except ApiException:
                        continue
                
                return False
                
        except Exception as e:
            logger.error(f"Error canceling job {job_name}: {str(e)}")
            return False
    
    def check_region_availability(self, region: str) -> bool:
        """Check if a region is available for deployment"""
        try:
            context_name = self._get_context_for_region(region)
            if not context_name:
                return False
            
            api_client = self.api_instances.get(context_name)
            if not api_client:
                return False
            
            # Check if we can list nodes
            core_api = api_client['core_v1']
            nodes = core_api.list_node()
            
            # Check if there are any ready nodes
            ready_nodes = 0
            for node in nodes.items:
                for condition in node.status.conditions:
                    if condition.type == "Ready" and condition.status == "True":
                        ready_nodes += 1
                        break
            
            return ready_nodes > 0
            
        except Exception as e:
            logger.error(f"Error checking availability for region {region}: {str(e)}")
            return False
    
    def get_region_metrics(self, region: str) -> Dict:
        """Get metrics for a specific region"""
        try:
            context_name = self._get_context_for_region(region)
            if not context_name:
                return {}
            
            api_client = self.api_instances.get(context_name)
            if not api_client:
                return {}
            
            core_api = api_client['core_v1']
            batch_api = api_client['batch_v1']
            
            # Get node information
            nodes = core_api.list_node()
            total_nodes = len(nodes.items)
            ready_nodes = 0
            
            for node in nodes.items:
                for condition in node.status.conditions:
                    if condition.type == "Ready" and condition.status == "True":
                        ready_nodes += 1
                        break
            
            # Get job information
            jobs = batch_api.list_namespaced_job(namespace='default')
            total_jobs = len(jobs.items)
            running_jobs = sum(1 for job in jobs.items if job.status.active)
            completed_jobs = sum(1 for job in jobs.items if job.status.succeeded)
            failed_jobs = sum(1 for job in jobs.items if job.status.failed)
            
            return {
                'region': region,
                'total_nodes': total_nodes,
                'ready_nodes': ready_nodes,
                'total_jobs': total_jobs,
                'running_jobs': running_jobs,
                'completed_jobs': completed_jobs,
                'failed_jobs': failed_jobs,
                'availability': ready_nodes > 0
            }
            
        except Exception as e:
            logger.error(f"Error getting metrics for region {region}: {str(e)}")
            return {}
    
    def _get_context_for_region(self, region: str) -> Optional[str]:
        """Get Kubernetes context name for a region"""
        # Map regions to context names
        region_context_map = {
            'us-east-1': 'aws-us-east-1',
            'us-west-2': 'aws-us-west-2',
            'us-west-1': 'aws-us-west-1',
            'eu-west-1': 'aws-eu-west-1',
            'eu-central-1': 'aws-eu-central-1',
            'ap-southeast-1': 'aws-ap-southeast-1',
            'gcp-us-central1': 'gcp-us-central1',
            'gcp-europe-west1': 'gcp-europe-west1',
            'azure-eastus': 'azure-eastus',
            'azure-westeurope': 'azure-westeurope'
        }
        
        context_name = region_context_map.get(region)
        if context_name and context_name in self.contexts:
            return context_name
        
        # Fallback: try to find context by region name
        for context_name in self.contexts.keys():
            if region in context_name:
                return context_name
        
        return None
    
    def list_jobs(self, region: str = None) -> List[Dict]:
        """List all jobs in a region or across all regions"""
        jobs = []
        
        try:
            if region:
                context_name = self._get_context_for_region(region)
                if not context_name:
                    return jobs
                
                api_client = self.api_instances.get(context_name)
                if not api_client:
                    return jobs
                
                batch_api = api_client['batch_v1']
                job_list = batch_api.list_namespaced_job(namespace='default')
                
                for job in job_list.items:
                    jobs.append({
                        'name': job.metadata.name,
                        'region': region,
                        'status': self._parse_job_status(job),
                        'created': job.metadata.creation_timestamp.isoformat() if job.metadata.creation_timestamp else None,
                        'labels': job.metadata.labels or {}
                    })
            else:
                # List jobs across all regions
                for context_name, api_client in self.api_instances.items():
                    try:
                        batch_api = api_client['batch_v1']
                        job_list = batch_api.list_namespaced_job(namespace='default')
                        
                        for job in job_list.items:
                            jobs.append({
                                'name': job.metadata.name,
                                'region': context_name,
                                'status': self._parse_job_status(job),
                                'created': job.metadata.creation_timestamp.isoformat() if job.metadata.creation_timestamp else None,
                                'labels': job.metadata.labels or {}
                            })
                    except Exception as e:
                        logger.error(f"Error listing jobs in context {context_name}: {str(e)}")
                        continue
            
            return jobs
            
        except Exception as e:
            logger.error(f"Error listing jobs: {str(e)}")
            return jobs

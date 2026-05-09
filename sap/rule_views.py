"""
Rule Management API endpoints for CRUD operations on fraud detection rules
"""
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q
from uuid import uuid4
from datetime import datetime

from .models import Rule, RuleSimulation


@csrf_exempt
@require_http_methods(["GET", "POST"])
def rules_list(request):
    """
    GET: List all rules with filtering, search, and pagination
    POST: Create a new rule
    """
    try:
        if request.method == "GET":
            # Get query parameters
            status = request.GET.get('status')
            module = request.GET.get('module')
            risk = request.GET.get('risk')
            search = request.GET.get('search', '')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            
            # Start with all rules
            queryset = Rule.objects.all()
            
            # Apply filters
            if status:
                queryset = queryset.filter(status=status)
            if module:
                queryset = queryset.filter(module=module)
            if risk:
                queryset = queryset.filter(risk=risk)
            if search:
                queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search))
            
            # Sort by created_date descending
            queryset = queryset.order_by('-created_date')
            
            # Paginate
            paginator = Paginator(queryset, page_size)
            page_obj = paginator.get_page(page)
            
            # Serialize rules with simulation history
            rules_data = []
            for rule in page_obj:
                rule_dict = rule.to_dict()
                # Get simulation history
                sims = rule.simulations.all().order_by('-run_at')
                rule_dict['simulationHistory'] = [sim.to_dict() for sim in sims]
                rules_data.append(rule_dict)
            
            return JsonResponse({
                'status': 'success',
                'data': rules_data,
                'pagination': {
                    'total': paginator.count,
                    'pages': paginator.num_pages,
                    'current_page': page,
                    'page_size': page_size,
                }
            })
        
        # POST: Create new rule
        else:
            body = json.loads(request.body)
            
            # Generate ID if not provided
            rule_id = body.get('id') or f"RULE-{uuid4().hex[:12].upper()}"
            
            # Create rule
            rule = Rule.objects.create(
                id=rule_id,
                name=body.get('name', ''),
                description=body.get('description', ''),
                status=body.get('status', 'DRAFT'),
                lifecycle=body.get('lifecycle', 'DRAFT'),
                module=body.get('module', 'FI'),
                risk=body.get('risk', 'MEDIUM'),
                version=body.get('version', '1.0.0'),
                origin=body.get('origin', 'API'),
                thresholds=body.get('thresholds', {}),
                cds_code=body.get('cdsCode', ''),
                created_by=body.get('createdBy', 'API'),
                deployed_env=body.get('deployedEnv'),
            )
            
            return JsonResponse({
                'status': 'success',
                'message': 'Rule created successfully',
                'data': rule.to_dict()
            }, status=201)
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def rule_detail(request, rule_id):
    """
    GET: Get a single rule with simulation history
    PUT: Update a rule
    DELETE: Delete a rule
    """
    try:
        rule = Rule.objects.get(id=rule_id)
    except Rule.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Rule not found'}, status=404)
    
    try:
        if request.method == "GET":
            rule_dict = rule.to_dict()
            # Include full simulation history
            sims = rule.simulations.all().order_by('-run_at')
            rule_dict['simulationHistory'] = [sim.to_dict() for sim in sims]
            return JsonResponse({'status': 'success', 'data': rule_dict})
        
        elif request.method == "PUT":
            body = json.loads(request.body)
            
            # Update fields
            if 'name' in body:
                rule.name = body['name']
            if 'description' in body:
                rule.description = body['description']
            if 'status' in body:
                rule.status = body['status']
            if 'lifecycle' in body:
                rule.lifecycle = body['lifecycle']
            if 'module' in body:
                rule.module = body['module']
            if 'risk' in body:
                rule.risk = body['risk']
            if 'version' in body:
                rule.version = body['version']
            if 'thresholds' in body:
                rule.thresholds = body['thresholds']
            if 'cdsCode' in body:
                rule.cds_code = body['cdsCode']
            if 'deployedEnv' in body:
                rule.deployed_env = body['deployedEnv']
            if 'activatedAt' in body and body['activatedAt']:
                rule.activated_at = datetime.fromisoformat(body['activatedAt'].replace('Z', '+00:00'))
            
            rule.save()
            
            rule_dict = rule.to_dict()
            sims = rule.simulations.all().order_by('-run_at')
            rule_dict['simulationHistory'] = [sim.to_dict() for sim in sims]
            
            return JsonResponse({
                'status': 'success',
                'message': 'Rule updated successfully',
                'data': rule_dict
            })
        
        elif request.method == "DELETE":
            rule.delete()
            return JsonResponse({
                'status': 'success',
                'message': 'Rule deleted successfully'
            })
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def run_simulation(request, rule_id):
    """
    Run a simulation for a rule and save results
    """
    try:
        rule = Rule.objects.get(id=rule_id)
    except Rule.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Rule not found'}, status=404)
    
    try:
        body = json.loads(request.body)
        
        # Create simulation result
        sim_id = f"SIM-{uuid4().hex[:12].upper()}"
        simulation = RuleSimulation.objects.create(
            rule=rule,
            sim_id=sim_id,
            environment=body.get('environment', 'QA'),
            mode=body.get('mode', 'test'),
            transactions_scanned=body.get('transactionsScanned', 0),
            false_positive_rate=body.get('falsePositiveRate', 0.0),
            performance=body.get('performance', '< 90ms'),
            anomalies_detected=body.get('anomaliesDetected', 0),
            date_from=body.get('dateFrom'),
            date_to=body.get('dateTo'),
        )
        
        # Update rule status to SIMULATION if not already
        if rule.status == 'DRAFT':
            rule.status = 'SIMULATION'
            rule.lifecycle = 'SIMULATION'
            rule.save()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Simulation created successfully',
            'data': simulation.to_dict()
        }, status=201)
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def activate_rule(request, rule_id):
    """
    Activate a rule (mark as ACTIVE and set activatedAt timestamp)
    """
    try:
        rule = Rule.objects.get(id=rule_id)
    except Rule.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Rule not found'}, status=404)
    
    try:
        # Check if rule has simulations
        if not rule.simulations.exists():
            return JsonResponse({
                'status': 'error',
                'message': 'Rule must have at least one simulation before activation'
            }, status=400)
        
        rule.status = 'ACTIVE'
        rule.lifecycle = 'ACTIVE'
        rule.activated_at = datetime.now()
        rule.save()
        
        rule_dict = rule.to_dict()
        sims = rule.simulations.all().order_by('-run_at')
        rule_dict['simulationHistory'] = [sim.to_dict() for sim in sims]
        
        return JsonResponse({
            'status': 'success',
            'message': 'Rule activated successfully',
            'data': rule_dict
        })
    
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def deploy_rule(request, rule_id):
    """
    Deploy a rule to a specific SAP environment
    """
    try:
        rule = Rule.objects.get(id=rule_id)
    except Rule.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Rule not found'}, status=404)
    
    try:
        body = json.loads(request.body)
        environment = body.get('environment', 'QA')
        
        rule.deployed_env = environment
        rule.status = 'DEPLOYED'
        rule.lifecycle = 'DEPLOYED'
        rule.save()
        
        rule_dict = rule.to_dict()
        sims = rule.simulations.all().order_by('-run_at')
        rule_dict['simulationHistory'] = [sim.to_dict() for sim in sims]
        
        return JsonResponse({
            'status': 'success',
            'message': f'Rule deployed to {environment} successfully',
            'data': rule_dict
        })
    
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def rule_statistics(request):
    """
    Get statistics about rules
    """
    try:
        total = Rule.objects.count()
        draft = Rule.objects.filter(status='DRAFT').count()
        simulation = Rule.objects.filter(status='SIMULATION').count()
        active = Rule.objects.filter(status='ACTIVE').count()
        deployed = Rule.objects.filter(status='DEPLOYED').count()
        archived = Rule.objects.filter(status='ARCHIVED').count()
        
        by_module = {}
        for module in ['FI', 'CO', 'MM', 'SD', 'HR', 'PM', 'PP']:
            by_module[module] = Rule.objects.filter(module=module).count()
        
        by_risk = {
            'LOW': Rule.objects.filter(risk='LOW').count(),
            'MEDIUM': Rule.objects.filter(risk='MEDIUM').count(),
            'HIGH': Rule.objects.filter(risk='HIGH').count(),
            'CRITICAL': Rule.objects.filter(risk='CRITICAL').count(),
        }
        
        return JsonResponse({
            'status': 'success',
            'data': {
                'total': total,
                'byStatus': {
                    'draft': draft,
                    'simulation': simulation,
                    'active': active,
                    'deployed': deployed,
                    'archived': archived,
                },
                'byModule': by_module,
                'byRisk': by_risk,
            }
        })
    
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

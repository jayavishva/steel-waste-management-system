import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Avg
from .forms import WasteInputForm
from .models import WasteRecord
from .ml_model import (
    predict_strategy, ACCURACY, STRATEGY_DIST,
    WASTETYPE_DIST, MATERIAL_DIST, PROCESS_DIST, TOTAL_RECORDS
)




# ── Public Home ───────────────────────────────────────────────────────────────
def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


# ── Analytics ─────────────────────────────────────────────────────────────────
@login_required
def analytics(request):
    qs = WasteRecord.objects.filter(user=request.user)
    counts = {s: qs.filter(predicted_strategy=s).count() for s in ['REDUCE','REUSE','RECYCLE','TREATMENT']}
    return render(request, 'analytics.html', {
        'total_predictions': qs.count(),
        'strategy_counts': qs.values('predicted_strategy').annotate(count=Count('id')).order_by('-count'),
        'reduce_count': counts['REDUCE'], 'reuse_count': counts['REUSE'],
        'recycle_count': counts['RECYCLE'], 'treatment_count': counts['TREATMENT'],
    })


# ── Profile ───────────────────────────────────────────────────────────────────
@login_required
def profile(request):
    return render(request, 'profile.html', {
        'prediction_count': WasteRecord.objects.filter(user=request.user).count(),
    })

# ── Dashboard ─────────────────────────────────────────────────────────────────
@login_required
def dashboard(request):
    total_predictions = WasteRecord.objects.filter(user=request.user).count()
    avg_confidence    = WasteRecord.objects.filter(user=request.user).aggregate(
                            Avg('confidence'))['confidence__avg'] or 0
    strategy_counts   = (
        WasteRecord.objects.filter(user=request.user)
        .values('predicted_strategy')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    recent = WasteRecord.objects.filter(user=request.user)[:5]

    return render(request, 'dashboard.html', {
        'accuracy':          ACCURACY,
        'total_records':     TOTAL_RECORDS,
        'total_predictions': total_predictions,
        'avg_confidence':    round(avg_confidence, 1),
        'strategy_dist':     json.dumps(STRATEGY_DIST),
        'wastetype_dist':    json.dumps(WASTETYPE_DIST),
        'material_dist':     json.dumps(MATERIAL_DIST),
        'process_dist':      json.dumps(PROCESS_DIST),
        'strategy_counts':   strategy_counts,
        'recent':            recent,
    })


# ── Predict ───────────────────────────────────────────────────────────────────
@login_required
def predict(request):
    form = WasteInputForm()

    if request.method == 'POST':
        form = WasteInputForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            strategy, meta, confidence = predict_strategy(
                raw_material         = d['raw_material'],
                production_process   = d['production_process'],
                material_quantity_kg = d['material_quantity_kg'],
                temperature_c        = d['temperature_c'],
                production_time_hr   = d['production_time_hr'],
                waste_type           = d['waste_type'],
                waste_quantity_kg    = d['waste_quantity_kg'],
                hazardous            = d['hazardous'],
                recyclable           = d['recyclable'],
            )

            record = WasteRecord.objects.create(
                user                 = request.user,
                raw_material         = d['raw_material'],
                production_process   = d['production_process'],
                material_quantity_kg = d['material_quantity_kg'],
                temperature_c        = d['temperature_c'],
                production_time_hr   = d['production_time_hr'],
                waste_type           = d['waste_type'],
                waste_quantity_kg    = d['waste_quantity_kg'],
                hazardous            = d['hazardous'],
                recyclable           = d['recyclable'],
                predicted_strategy   = strategy,
                confidence           = confidence,
                action_taken         = meta.get('action', ''),
            )

            return render(request, 'result.html', {
                'data':       d,
                'strategy':   strategy,
                'meta':       meta,
                'confidence': confidence,
                'record_id':  record.id,
            })

    return render(request, 'predict.html', {'form': form})


# ── History ───────────────────────────────────────────────────────────────────
@login_required
def history(request):
    strategy_filter = request.GET.get('strategy', '')
    records = WasteRecord.objects.filter(user=request.user)
    if strategy_filter:
        records = records.filter(predicted_strategy=strategy_filter)

    return render(request, 'history.html', {
        'records':         records,
        'strategy_filter': strategy_filter,
        'strategies':      ['REDUCE', 'RECYCLE', 'REUSE', 'TREATMENT'],
    })


# ── Delete Record ─────────────────────────────────────────────────────────────
@login_required
def delete_record(request, pk):
    record = get_object_or_404(WasteRecord, pk=pk, user=request.user)
    record.delete()
    return redirect('history')


# ── API Docs ──────────────────────────────────────────────────────────────────
@login_required
def api_docs(request):
    return render(request, 'api_docs.html')


# ── API Stats (AJAX) ──────────────────────────────────────────────────────────
@login_required
def api_stats(request):
    live_counts = (
        WasteRecord.objects.filter(user=request.user)
        .values('predicted_strategy')
        .annotate(count=Count('id'))
    )
    return JsonResponse({
        'live_strategy_counts': list(live_counts),
        'total': WasteRecord.objects.filter(user=request.user).count(),
    })

# Django Views for World Cup 2026 Team Analysis
from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Count, Avg
from .models import Teams, Players, Matches, Stats

def get_team_detail_data(team_id):
    if not team_id:
        return None
    try:
        selected_team = Teams.objects.get(team_id=team_id)
        team_ranks = {'rank_in_48': 1, 'elo_in_48': 1}
        
        rank_count = Teams.objects.filter(rank__lt=selected_team.rank).count()
        team_ranks['rank_in_48'] = rank_count + 1
        elo_count = Teams.objects.filter(elo__gt=selected_team.elo).count()
        team_ranks['elo_in_48'] = elo_count + 1
        
        stats_result = Players.objects.filter(team_id=team_id).aggregate(
            total=Sum('value_m'), avg_height=Avg('height_cm'), avg_age=Avg('age'), avg_caps=Avg('caps')
        )
        total_value = float(stats_result['total']) if stats_result['total'] is not None else 0.0
        
        avg_height = float(stats_result['avg_height']) if stats_result['avg_height'] is not None else 0.0
        avg_age = float(stats_result['avg_age']) if stats_result['avg_age'] is not None else 0.0
        avg_caps = float(stats_result['avg_caps']) if stats_result['avg_caps'] is not None else 0.0
        
        position_stats = []
        for pos in ['FWD', 'MID', 'DEF', 'GK']:
            pos_players = Players.objects.filter(team_id=team_id, position=pos)
            metrics = pos_players.aggregate(count=Count('player_id'), total=Sum('value_m'), avg=Avg('value_m'))
            p_count = metrics['count'] if metrics['count'] is not None else 0
            p_total = float(metrics['total']) if metrics['total'] is not None else 0.0
            p_avg = float(metrics['avg']) if metrics['avg'] is not None else 0.0
            p_percentage = (p_total / total_value * 100) if total_value > 0 else 0.0
            position_stats.append({
                'position': pos, 'count': p_count, 'total': p_total, 'avg': p_avg, 'percentage': p_percentage
            })
        
        top_players = []
        db_top_players = Players.objects.filter(team_id=team_id).order_by('-value_m')[:4]
        for p in db_top_players:
            p_val = float(p.value_m) if p.value_m is not None else 0.0
            p_percentage = (p_val / total_value * 100) if total_value > 0 else 0.0
            top_players.append({
                'name': p.name, 
                'value_m': p_val, 
                'percentage': p_percentage, 
                'position': p.position,
                'caps': p.caps if p.caps is not None else 0, 
                'height_cm': p.height_cm if p.height_cm is not None else 0, 
                'age': p.age if p.age is not None else 0,
                'club': p.club,  
            })
            
        senior_players = []
        db_senior_players = Players.objects.filter(team_id=team_id).order_by('-caps')[:4]
        for p in db_senior_players:
            p_val = float(p.value_m) if p.value_m is not None else 0.0
            p_percentage = (p_val / total_value * 100) if total_value > 0 else 0.0
            senior_players.append({
                'name': p.name, 
                'value_m': p_val, 
                'percentage': p_percentage, 
                'position': p.position,
                'caps': p.caps if p.caps is not None else 0, 
                'height_cm': p.height_cm if p.height_cm is not None else 0, 
                'age': p.age if p.age is not None else 0,
                'club': p.club,  
            })
            
        return {
            'team': selected_team,
            'rank_in_48': team_ranks['rank_in_48'],
            'elo_in_48': team_ranks['elo_in_48'],
            'total_value': total_value,
            'avg_height': avg_height,
            'avg_age': avg_age,
            'avg_caps': avg_caps,
            'position_stats': position_stats,
            'top_players': top_players,
            'senior_players': senior_players
        }
    except Teams.DoesNotExist:
        return None

def dashboard(request):
    all_teams = Teams.objects.all().order_by('team')   

    total_teams_count = all_teams.count()
    global_player_metrics = Players.objects.aggregate(
        total_players=Count('player_id'), avg_value=Avg('value_m'),
        avg_height=Avg('height_cm'), avg_age=Avg('age'), avg_caps=Avg('caps'), total_value_sum=Sum('value_m')
    )
    global_total_value = float(global_player_metrics['total_value_sum']) if global_player_metrics['total_value_sum'] else 0.0
    global_avg_team_value = global_total_value / total_teams_count if total_teams_count > 0 else 0.0
    
    global_stats = {
        'teams_count': total_teams_count, 'players_count': global_player_metrics['total_players'],
        'avg_team_value': global_avg_team_value, 'avg_value': float(global_player_metrics['avg_value']) if global_player_metrics['avg_value'] else 0.0,
        'avg_height': float(global_player_metrics['avg_height']) if global_player_metrics['avg_height'] else 0.0,
        'avg_age': float(global_player_metrics['avg_age']) if global_player_metrics['avg_age'] else 0.0,
        'avg_caps': float(global_player_metrics['avg_caps']) if global_player_metrics['avg_caps'] else 0.0,
    }
    
    global_position_stats = []
    for pos in ['FWD', 'MID', 'DEF', 'GK']:
        pos_metrics = Players.objects.filter(position=pos).aggregate(count=Count('player_id'), avg_val=Avg('value_m'))
        global_position_stats.append({
            'position': pos, 'count': pos_metrics['count'] if pos_metrics['count'] else 0, 'avg_value': float(pos_metrics['avg_val']) if pos_metrics['avg_val'] else 0.0
        })

    selected_team_id = request.GET.get('team_id')
    
    team_data = get_team_detail_data(selected_team_id)
    
    selected_team = team_data['team'] if team_data else None
    total_value = team_data['total_value'] if team_data else 0.0
    team_averages = {
        'avg_height': team_data['avg_height'] if team_data else 0.0,
        'avg_age': team_data['avg_age'] if team_data else 0.0,
        'avg_caps': team_data['avg_caps'] if team_data else 0.0,
    }
    position_stats = team_data['position_stats'] if team_data else []
    top_players = team_data['top_players'] if team_data else []
    senior_players = team_data['senior_players'] if team_data else []
    
    team_ranks = {
        'rank_in_48': team_data['rank_in_48'] if team_data else 1,
        'elo_in_48': team_data['elo_in_48'] if team_data else 1
    }

    context = {
        'all_teams': all_teams,
        'selected_team': selected_team,
        'selected_team_id': selected_team_id,
        'total_value': total_value,
        'team_averages': team_averages,
        'position_stats': position_stats,
        'top_players': top_players,
        'senior_players': senior_players,
        'global_stats': global_stats,
        'global_position_stats': global_position_stats,
        'team_ranks': team_ranks,
    }
    return render(request, 'core/dashboard.html', context)

def compare(request):
    all_teams = Teams.objects.all().order_by('team') 
    
    team_a_id = request.GET.get('team_a')
    team_b_id = request.GET.get('team_b')
    
    team_a_data = get_team_detail_data(team_a_id)
    team_b_data = get_team_detail_data(team_b_id)
    
    context = {
        'all_teams': all_teams,
        'team_a_id': team_a_id,
        'team_b_id': team_b_id,
        'team_a_data': team_a_data,
        'team_b_data': team_b_data,
    }
    return render(request, 'core/compare.html', context)

def matches_list(request):
    all_matches = Matches.objects.select_related('home_team', 'away_team').all()
    
    completed_matches = all_matches.filter(status='Completed')
    scheduled_matches = all_matches.filter(status='Scheduled')
    
    context = {
        'completed_matches': completed_matches,
        'scheduled_matches': scheduled_matches,
        'all_matches': all_matches,
    }
    
    return render(request, 'core/matches_list.html', context)

def match_detail(request, match_id):

    match = get_object_or_404(Matches.objects.select_related('home_team', 'away_team'), match_id=match_id)
    stats_list = Stats.objects.filter(match=match)
    
    home_stats = None
    away_stats = None
    
    for stat in stats_list:
        if stat.team == match.home_team:
            home_stats = stat
        elif stat.team == match.away_team:
            away_stats = stat

    ratios = {
        'possession': 50, 'shots': 50, 'on_target': 50, 
        'corners': 50, 'fouls': 50, 'offsides': 50, 'saves': 50
    }

    if home_stats and away_stats:
        ratios['possession'] = home_stats.possession
        
        def calc_ratio(home_val, away_val):
            total = (home_val or 0) + (away_val or 0)
            if total == 0:
                return 50 
            return int((home_val or 0) / total * 100)

        ratios['shots'] = calc_ratio(home_stats.shots, away_stats.shots)
        ratios['on_target'] = calc_ratio(home_stats.on_target, away_stats.on_target)
        ratios['corners'] = calc_ratio(home_stats.corners, away_stats.corners)
        ratios['fouls'] = calc_ratio(home_stats.fouls, away_stats.fouls)
        ratios['offsides'] = calc_ratio(home_stats.offsides, away_stats.offsides)
        ratios['saves'] = calc_ratio(home_stats.saves, away_stats.saves)

    context = {
        'match': match,
        'home_stats': home_stats,
        'away_stats': away_stats,
        'ratios': ratios, 
    }
    
    return render(request, 'core/match_detail.html', context)

def overview(request):

    context = {
        'page_title': '專案總覽 | 2026 世界盃數據分析與預測系統'
    }
    return render(request, 'core/overview.html', context)


def insights(request):

    context = {
        'page_title': '賽前數據洞察 | 2026 世界盃數據分析與預測系統'
    }
    return render(request, 'core/insights.html', context)


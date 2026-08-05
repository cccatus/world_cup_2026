# Django models for the World Cup project, including Teams, Players, Matches, and Stats.
from django.db import models

class Teams(models.Model):
    team_id = models.IntegerField(primary_key=True)
    team = models.CharField(max_length=40)
    code = models.CharField(max_length=4, unique=True)  
    confederation = models.CharField(max_length=20)
    rank = models.IntegerField(blank=True, null=True)
    elo = models.IntegerField(blank=True, null=True)
    value_m = models.FloatField(blank=True, null=True)  # 統一為單數 value_m

    class Meta:
        managed = True
        db_table = 'teams'

    def __str__(self):
        return f"{self.team} ({self.code})"

class Players(models.Model):
    player_id = models.IntegerField(primary_key=True)
    team = models.ForeignKey(
        'Teams', on_delete=models.CASCADE, related_name='players', 
        null=True, blank=True)
    name = models.CharField(max_length=60)
    position = models.CharField(max_length=4, blank=True, null=True)
    value_m = models.FloatField(blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    height_cm = models.FloatField(blank=True, null=True)
    caps = models.IntegerField(blank=True, null=True)
    club = models.CharField(max_length=40, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'players'

    def __str__(self):
        return self.name

class Matches(models.Model):
    match_id = models.IntegerField(primary_key=True)
    date = models.DateField()
    stage = models.CharField(max_length=50)
    stadium = models.CharField(max_length=100)
    city = models.CharField(max_length=50)
    status = models.CharField(max_length=20)  # Completed / Scheduled
    
    home_team = models.ForeignKey(
        'Teams', 
        to_field='code',
        db_column='home_code', 
        on_delete=models.CASCADE,
        related_name='home_matches'
    )

    away_team = models.ForeignKey(
        'Teams', 
        to_field='code',
        db_column='away_code', 
        on_delete=models.CASCADE,
        related_name='away_matches'
    )
    
    home_score = models.IntegerField(null=True, blank=True)
    away_score = models.IntegerField(null=True, blank=True)
    home_penalty = models.IntegerField(null=True, blank=True)
    away_penalty = models.IntegerField(null=True, blank=True)
    result_type = models.CharField(max_length=20, null=True, blank=True)
    home_xg = models.FloatField(null=True, blank=True)
    away_xg = models.FloatField(null=True, blank=True)
    home_keeper = models.CharField(max_length=100, null=True, blank=True)
    away_keeper = models.CharField(max_length=100, null=True, blank=True)
    mvp = models.CharField(max_length=100, null=True, blank=True)
    referee = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        managed = True
        db_table = 'matches'  
        ordering = ['date', 'match_id']

    def __str__(self):
        return f"Match {self.match_id}: {self.home_team.code} vs {self.away_team.code}"


class Stats(models.Model):

    id = models.AutoField(primary_key=True)  

    match = models.ForeignKey('Matches', on_delete=models.CASCADE, related_name='stats')

    team = models.ForeignKey('Teams', on_delete=models.CASCADE, related_name='stats')
    
    possession = models.IntegerField(blank=True, null=True)
    shots = models.IntegerField(blank=True, null=True)
    on_target = models.IntegerField(blank=True, null=True)
    corners = models.IntegerField(blank=True, null=True)
    fouls = models.IntegerField(blank=True, null=True)
    offsides = models.IntegerField(blank=True, null=True)
    saves = models.IntegerField(blank=True, null=True)
    mvp = models.CharField(max_length=60, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'stats'

    def __str__(self):
        return f"Stats - Match {self.match_id} ({self.team.code})"
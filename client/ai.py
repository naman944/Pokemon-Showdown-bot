from include import Ply, RPly, CHARIZARD, BLASTOISE, VENUSAUR, PIKACHU, Battle, BattleOrder, TEAMS, valid_move, get_pokemon, calc_damage
from poke_env.environment.move import Move
from poke_env.environment.pokemon import Pokemon
from poke_env.environment.status import Status
from poke_env.environment.pokemon_type import PokemonType

import numpy as np
import random 
import math
"""
Use Ply.possible_moves(battle) to get a list of all possible actions that you can take.
Function valid_move(battle, move) returns True if the chosen move passes basic sanity checks for the current battle.
Still, try to make sure your chosen move is in the possible moves returned by Ply.possible_moves.
order = Pokemon to switch, or move to use
"""
"""
Use battle.active_pokemon to get the Pokemon object for your current active pokemon
Use battle.opponent_active_pokemon to get the Pokemon object for the opponent's current active pokemon
Use battle.team or battle.opponent_team to get a dict of <identifier, Pokemon object> for either side's team
"""
"""
Use pokemon.current_hp_fraction to get the hp % of a pokemon.
Use pokemon.types to get the list of types for a pokemon 
Use get_pokemon(pokemon) on the pokemon object, to get the moves and stats for the opponent pokemon
These can be accessed using pokemon.moves (which returns a dict of <identifier, Move object>)
and pokemon.stats (which returns a dict of <stat, stat value>)
You can use math.floor(pokemon.stats["hp"] * pokemon.current_hp_fraction) to find the absolute
value of hp remaining.
Use calc_damage(pkmn1, pkmn2) to get a dict of <move, damage_values> for each move of pkmn1 against pkmn2.
damage_values is a list of 16 integers, each of which is equally likely to be the amount of damage dealt.
There is a 1/24 chance of a critical hit, and you can do calc_damage(pkmn1, pkmn2, is_crit=True) to find
the damage_values in case of a critical hit.
You can subtract this value from the value of hp remaining, to get the pokemon's new hp after 
the attack. Do NOT edit the pokemon._current_hp field as it is private (maintained by the simulator),
instead just use the method described above to track the hp.
"""
"""
Use pokemon.status_counter to find the turn count for sleep / toxic.
Use pokemon.status to find the status of a Pokemon 
(Status.SLP = sleeping, Status.TOX = toxic poison)
Use pokemon.effects to get a dict of active effects on a Pokemon, eg Effect.TAUNT
"""
"""
Use move.type to find the type of a move
Use move.type.damage_multiplier(*pokemon.types, type_chart=GenData.from_gen(7).type_chart) to find move effectiveness on pokemon object
Use move.base_power and move.accuracy to find the details of a move.
Use move.recoil to find % of damage dealt by move as recoil.
Use move.current_pp to find the remaining pp for a move.
You can use compare this value to figure out the move of the opponent on the previous turn.
"""
"""
The Ply.possible_moves returns a list of BattleOrder objects.
Each of them are either:
object.order is a Move (indicating an attack)
object.order is a Pokemon (indicating a switch)
"""
"""
The choose_move_strongest(battle) function is given, to give an idea of a basic AI that is (much) better than random.
It picks the move that is strongest against the current opposite Pokemon.
How can you improve it?
It does not use status moves (Sleep Powder, Toxic, Taunt, Recover). 
It does not switch Pokemon or account for enemy switching. 
It does not account for the enemy Pokemon damage dealt to you.
It does not account for the enemy Pokemon being faster than you (and possible KOing you first).
"""
def choose_move_strongest(battle):
    all_moves = Ply.possible_moves(battle)
    my_pkmn = battle.active_pokemon
    enem_pkmn = get_pokemon(battle.opponent_active_pokemon)
    damages = calc_damage(my_pkmn, enem_pkmn)
    max_damages = []

    for move in all_moves:
        # print(move.order, end = " ")
        if isinstance(move.order, Move):
            max_damages.append(np.mean(damages[move.order.id]))
        elif isinstance(move.order, Pokemon) and my_pkmn.status == Status.FNT:
            # select next Pokemon to send out, when current Pokemon has fainted
                # next_damages = calc_damage(move.order, enem_pkmn)
                # max_damages.append(max([np.mean(x) for x in next_damages.values()]))
            max_damages.append(0)
        else:
            max_damages.append(0)

    # print()
    # print("Damage of each choice ", max_damages)

    best_move = all_moves[np.argmax(max_damages)]
    return best_move

class AIPly1(RPly):
    # set team you want to use
    TEAM = CHARIZARD

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # initialize any variables here
        self.last_switch_turn=-999

    def teampreview(self, battle):
        # function to choose lead pokemon
        mon_performance = {}

        # For each pokemon, compute value based on opponent team members
        # replace random.random() with evaluator
        for i, mon in enumerate(battle.team.values()):
            mon_performance[i] = np.mean(
                [
                    random.random() for opp in battle.opponent_team.values()
                ]
            )

        # We sort our mons by performance
        ordered_mons = sorted(mon_performance, key=lambda k: -mon_performance[k])

        # showdown's indexes start from 1
        return "/team " + "".join([str(i + 1) for i in ordered_mons])

    def choose_move(self, battle):
        my_pkmn = battle.active_pokemon
        pkmn = get_pokemon(battle.opponent_active_pokemon)
        damages = calc_damage(battle.active_pokemon, pkmn)
        # see below for how to collect some important data
        '''
        print(my_pkmn.current_hp, my_pkmn.current_hp_fraction, my_pkmn.species, my_pkmn.types, my_pkmn.stats)
        for name, move in my_pkmn.moves.items():
            print(name, move.accuracy, move.base_power, move.type, move.current_pp, end=" ")
        print()
        print(math.floor(pkmn.stats["hp"] * pkmn.current_hp_fraction), pkmn.current_hp_fraction, pkmn.species, pkmn.types, pkmn.stats)
        # operate on this object
        for name, move in pkmn.moves.items():
            print(name, move.accuracy, move.base_power, move.type, move.current_pp, end=" ")
        print()
        print(damages)
        '''
        # Implement function here, currently returns strongest move
        all_moves=Ply.possible_moves(battle)
        enem_pkmn=pkmn
        max_damages=[]
        
        # Calculate damage for each possible move
        for move in all_moves:
            if isinstance(move.order, Move):
                max_damages.append(np.mean(damages[move.order.id]))
            elif isinstance(move.order, Pokemon) and my_pkmn.status == Status.FNT:
                max_damages.append(0)
            else:
                max_damages.append(0)
        
        best_damage=max(max_damages)
        best_move = all_moves[np.argmax(max_damages)]
        
        enemy_damages=calc_damage(enem_pkmn,my_pkmn)
        enemy_max_damage=max(
            [np.max(v) for v in enemy_damages.values()]
        )
        enemy_mean_damage=max(
            [np.mean(v) for v in enemy_damages.values()]
        )
        
    
            # Speed check (who attacks first)
        my_speed = my_pkmn.stats["spe"]
        enemy_speed = enem_pkmn.stats["spe"]
        
        my_hp = math.floor(
            my_pkmn.stats["hp"] * my_pkmn.current_hp_fraction
        )
        enemy_hp = math.floor(
            enem_pkmn.stats["hp"] * enem_pkmn.current_hp_fraction
        )
        
        current_turn=battle.turn
        can_switch=(current_turn -self.last_switch_turn) >1
        
        # Switching
        
        # SPECIAL CASE: My Pokemon just fainted - choose best switch
        if my_pkmn.status == Status.FNT:
            switch_scores = []

            for move in all_moves:
                if not isinstance(move.order, Pokemon):
                    continue
                if move.order.fainted:
                    continue

                switch_pkmn = move.order
                switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)

                if switch_hp <= 0:
                    continue

                # Calculate damage opponent deals to this switch option
                switch_takes_damage = calc_damage(enem_pkmn, switch_pkmn)
                avg_damage_taken = max([np.mean(v) for v in switch_takes_damage.values()]) if switch_takes_damage else 999

                # Calculate damage this switch deals to opponent
                switch_deals_damage = calc_damage(switch_pkmn, enem_pkmn)
                avg_damage_dealt = max([np.mean(v) for v in switch_deals_damage.values()]) if switch_deals_damage else 0

                # Score based on:
                # 1. Minimize damage taken (as % of HP)
                # 2. Maximize damage dealt (as % of enemy HP)
                damage_taken_ratio = avg_damage_taken / switch_hp if switch_hp > 0 else 999
                damage_dealt_ratio = avg_damage_dealt / max(enemy_hp, 1)

                # Lower score is better (take less damage, deal more damage)
                score = damage_taken_ratio - (damage_dealt_ratio * 2)

                switch_scores.append({
                    'move': move,
                    'score': score,
                    'damage_taken': avg_damage_taken,
                    'damage_dealt': avg_damage_dealt,
                    'hp': switch_hp,
                    'name': switch_pkmn.species
                })

            # Sort by score (lower is better)
            switch_scores.sort(key=lambda x: x['score'])

            if len(switch_scores) > 0:
                best_switch = switch_scores[0]['move']
                return best_switch
            
        # PRIORITY 0: Check for status moves (Spore, Toxic, Nasty Plot, Taunt)
        for i, move in enumerate(all_moves):
            if not isinstance(move.order, Move):
                continue
            move_obj = move.order

            # Use Spore if we're faster and enemy has no status
            if move_obj.id in ['spore'] and my_speed > enemy_speed:
                if enem_pkmn.status is None:
                    return move

            # Use Toxic for stall strategy (if enemy has high HP and we're not in danger)
            if move_obj.id in ['toxic'] and my_hp > my_pkmn.stats["hp"] * 0.4:
                if enem_pkmn.status is None:
                    if PokemonType.POISON not in enem_pkmn.types and \
                        PokemonType.STEEL not in enem_pkmn.types:
                        # CHECK 3: Only use if enemy has high HP
                        if enemy_hp > enem_pkmn.stats["hp"] * 0.7:
                            return move
                

            # # Use Nasty Plot if we're faster and can survive a hit
            # if move_obj.id in ['nastyplot'] and my_speed > enemy_speed:
            #     if my_hp > enemy_mean_damage * 1.2:
            #         return move

            # Use Taunt if enemy might use status/setup moves
            # if move_obj.id in ['taunt'] and my_speed > enemy_speed:
            #     if enemy_hp > enem_pkmn.stats["hp"] * 0.5:
            #         return move
                
        # PRIORITY 1: Look for guaranteed KO with best accuracy - FIXED BUG
        if enemy_hp <= enem_pkmn.stats["hp"]:
            killing_moves = []
            for i, move in enumerate(all_moves):
                if not isinstance(move.order, Move):  # FIXED: was checking Pokemon instead of Move
                    continue

                move_damage = max_damages[i]
                move_obj = move.order

                # Check if this move can KO
                if move_damage >= enemy_hp:
                    # Get move accuracy (default to 100 if True/None)
                    accuracy = move_obj.accuracy if move_obj.accuracy else 100
                    if accuracy is True:
                        accuracy = 100

                    # Calculate expected damage accounting for accuracy
                    expected_damage = move_damage * (accuracy / 100.0)

                    killing_moves.append({
                        'move': move,
                        'accuracy': accuracy,
                        'damage': move_damage,
                        'expected_damage': expected_damage
                    })

            # If we have multiple killing moves, pick the most accurate one
            if len(killing_moves) > 0:
                killing_moves.sort(key=lambda x: (-x['accuracy'], -x['damage']))
                return killing_moves[0]['move']
        
        # PRIORITY 1: Check if we're in critical danger (low HP + enemy can KO us)
        # Switch BEFORE trying to attack, even if we can KO them
        if can_switch and my_hp <= my_pkmn.stats["hp"] * 0.35:  # We're at 20% HP or less
            # Check if enemy can KO us
            if enemy_mean_damage >= my_hp * 0.7:  # Enemy can likely KO us
                # Try to switch to safety
                switch_options = []
                
                for move in all_moves:
                    if not isinstance(move.order, Pokemon):
                        continue
                    if move.order.fainted:
                        continue
                        
                    switch_pkmn = move.order
                    switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
                    switch_speed = switch_pkmn.stats["spe"]
                    
                    # Skip if no HP
                    if switch_hp <= 0:
                        continue
                    
                    switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
                    avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()])
                    
                    my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
                    avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()])
                    
                    # Skip if will get KO'd immediately
                    if switch_hp < avg_takedmg and enemy_speed > switch_speed:
                        continue
                    
                    score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
                    
                    switch_options.append({
                        'move': move,
                        'score': score
                    })
                
                switch_options.sort(key=lambda x: x['score'])
                
                if len(switch_options) > 0:
                    best_switch = switch_options[0]['move']
                    self.last_switch_turn = current_turn
                    return best_switch
        
        # PRIORITY 3: If opponent is faster and damage ratio is unfavorable, switch
        damage_ratio = enemy_mean_damage / max(best_damage, 1)
        if can_switch and damage_ratio > 1.5:
            switch_options = []
            for move in all_moves:
                if not isinstance(move.order, Pokemon):
                    continue
                if move.order.fainted:
                    continue

                switch_pkmn = move.order
                switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
                switch_speed = switch_pkmn.stats["spe"]

                # FIXED: Skip if no HP
                if switch_hp <= 0:
                    continue

                switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
                avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()]) if switch_pkmn_takedmg else 0

                my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
                avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()]) if my_switch_pkmn_givedmg else 0

                if switch_hp < avg_takedmg and enemy_speed > switch_speed:
                    continue

                score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
                switch_options.append({
                    'move': move,
                    'score': score,
                    'damage_given': avg_givedmg,
                    'damage_taken': avg_takedmg,
                    'hp': switch_hp
                })

            switch_options.sort(key=lambda x: x['score'])
            if len(switch_options) > 0:
                best_switch = switch_options[0]['move']
                self.last_switch_turn = current_turn
                return best_switch
            
        # PRIORITY 4: Enemy is faster and will KO us (but we can't KO them)
        if can_switch and enemy_speed > my_speed and enemy_mean_damage >= my_hp:
            switch_options = []
            for move in all_moves:
                if not isinstance(move.order, Pokemon):
                    continue
                if move.order.fainted:
                    continue

                switch_pkmn = move.order
                switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
                switch_speed = switch_pkmn.stats["spe"]

                # FIXED: Skip if no HP
                if switch_hp <= 0:
                    continue

                switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
                avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()]) if switch_pkmn_takedmg else 0

                my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
                avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()]) if my_switch_pkmn_givedmg else 0

                if switch_hp < avg_takedmg and enemy_speed > switch_speed:
                    continue

                score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
                switch_options.append({'move': move, 'score': score})

            switch_options.sort(key=lambda x: x['score'])
            if len(switch_options) > 0:
                best_switch = switch_options[0]['move']
                self.last_switch_turn = current_turn
                return best_switch
        
        # PRIORITY 5: Use priority moves when opponent is low HP and faster
        if enemy_speed > my_speed and enemy_hp < enem_pkmn.stats["hp"] * 0.3:
            for i, move in enumerate(all_moves):
                if not isinstance(move.order, Move):
                    continue
                move_obj = move.order

                # Check for priority moves (Mach Punch, Ice Shard)
                if move_obj.id in ['machpunch', 'iceshard']:
                    move_damage = max_damages[i]
                    if move_damage >= enemy_hp * 0.8:
                        return move

        # Default: use best attacking move
        return best_move
        
        # # 0.when hp is low 
        
        # if enemy_hp<=enem_pkmn.stats["hp"]:
            
        #     killing_moves=[]
            
        #     for i,move in enumerate(all_moves):
        #         if isinstance(move.order,Pokemon):
        #             move_damage=max_damages[i]
        #             move_obj=move.order
        #             # Check if this move can KO
        #             if move_damage >= enemy_hp:
        #                 # Get move accuracy (default to 100 if True/None)
        #                 accuracy = move_obj.accuracy if move_obj.accuracy else 100
        #                 if accuracy is True:
        #                     accuracy = 100
                        
        #                 killing_moves.append({
        #                     'move': move,
        #                     'accuracy': accuracy,
        #                     'damage': move_damage
        #                 })
            
        #     # If we have multiple killing moves, pick the most accurate one
        #     if len(killing_moves) > 0:
        #         # Sort by accuracy (highest first), then by damage
        #         killing_moves.sort(key=lambda x: (-x['accuracy'], -x['damage']))
        #         return killing_moves[0]['move']
        
        
        # # 1. if my hp is low but i can KO opponent with one hit 
        # if best_damage>=enemy_hp:
        #     return best_move
        
        # damage_ratio = enemy_mean_damage / max(best_damage, 1)  
        
        # # If opponent is good against me (does 1.5x+ more damage), switch to best counter
        # if can_switch and damage_ratio > 1.5:
        #     # Find best switch options
        #     switch_options = []
            
        #     for move in all_moves:
        #         if not isinstance(move.order, Pokemon):
        #             continue
        #         if move.order.fainted:  # Don't switch to fainted Pokemon
        #             continue
                    
        #         switch_pkmn = move.order
        #         switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
        #         switch_speed = switch_pkmn.stats["spe"]
                
        #         # Calculate damage taken by switch-in
        #         switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
        #         avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()])
                
        #         # Calculate damage given by switch-in
        #         my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
        #         avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()])
                
        #         # IMPORTANT: If switch Pokemon has low HP AND opponent is faster and can KO, skip it
        #         if switch_hp < avg_takedmg and enemy_speed > switch_speed:
        #             continue  # Don't use this Pokemon, go to next option
                
        #         # Score: prefer Pokemon that take less damage and deal more damage
        #         # Lower score is better
        #         if switch_hp > 0:
        #             score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
        #         else:
        #             score = float('inf')
                
        #         switch_options.append({
        #             'move': move,
        #             'score': score,
        #             'damage_given': avg_givedmg,
        #             'damage_taken': avg_takedmg,
        #             'hp': switch_hp
        #         })   
        
        #     switch_options.sort(key=lambda x: x['score'])
        #     if len(switch_options)>0:
        #         best_switch=switch_options[0]['move']
        #         self.last_switch_turn=current_turn
        #         return best_switch
        
        # # PRIORITY 3: Enemy is faster and will KO us (but we can't KO them)
        # if can_switch and enemy_speed > my_speed and enemy_mean_damage >= my_hp:
        #     # Find best switch options (same logic as above)
        #     switch_options = []
            
        #     for move in all_moves:
        #         if not isinstance(move.order, Pokemon):
        #             continue
        #         if move.order.fainted:
        #             continue
                    
        #         switch_pkmn = move.order
        #         switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
        #         switch_speed = switch_pkmn.stats["spe"]
                
        #         switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
        #         avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()])
                
        #         my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
        #         avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()])
                
        #         # Skip if switch Pokemon will get KO'd immediately
        #         if switch_hp < avg_takedmg and enemy_speed > switch_speed:
        #             continue
                
        #         if switch_hp > 0:
        #             score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
        #         else:
        #             score = float('inf')
                
        #         switch_options.append({
        #             'move': move,
        #             'score': score
        #         })
            
        #     switch_options.sort(key=lambda x: x['score'])
            
        #     if len(switch_options) > 0:
        #         best_switch = switch_options[0]['move']
        #         self.last_switch_turn = current_turn
        #         return best_switch
        
        # # Default: use best attacking move
        # return best_move
         
            
              

class AIPly2(RPly):
    # set team you want to use
    TEAM = BLASTOISE

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # initialize any variables here
        self.last_switch_turn=-999

    def teampreview(self, battle):
        # function to choose lead pokemon
        mon_performance = {}

        # For each pokemon, compute value based on opponent team members
        # replace random.random() with evaluator
        for i, mon in enumerate(battle.team.values()):
            mon_performance[i] = np.mean(
                [
                    random.random() for opp in battle.opponent_team.values()
                ]
            )

        # We sort our mons by performance
        ordered_mons = sorted(mon_performance, key=lambda k: -mon_performance[k])

        # showdown's indexes start from 1
        return "/team " + "".join([str(i + 1) for i in ordered_mons])

    def choose_move(self, battle):
        my_pkmn = battle.active_pokemon
        pkmn = get_pokemon(battle.opponent_active_pokemon)
        damages = calc_damage(battle.active_pokemon, pkmn)
        # see below for how to collect some important data
        '''
        print(my_pkmn.current_hp, my_pkmn.current_hp_fraction, my_pkmn.species, my_pkmn.types, my_pkmn.stats)
        for name, move in my_pkmn.moves.items():
            print(name, move.accuracy, move.base_power, move.type, move.current_pp, end=" ")
        print()
        print(math.floor(pkmn.stats["hp"] * pkmn.current_hp_fraction), pkmn.current_hp_fraction, pkmn.species, pkmn.types, pkmn.stats)
        # operate on this object
        for name, move in pkmn.moves.items():
            print(name, move.accuracy, move.base_power, move.type, move.current_pp, end=" ")
        print()
        print(damages)
        '''
        # Implement function here, currently returns strongest move
        all_moves=Ply.possible_moves(battle)
        enem_pkmn=pkmn
        max_damages=[]
        
        # Calculate damage for each possible move
        for move in all_moves:
            if isinstance(move.order, Move):
                max_damages.append(np.mean(damages[move.order.id]))
            elif isinstance(move.order, Pokemon) and my_pkmn.status == Status.FNT:
                max_damages.append(0)
            else:
                max_damages.append(0)
        
        best_damage=max(max_damages)
        best_move = all_moves[np.argmax(max_damages)]
        
        enemy_damages=calc_damage(enem_pkmn,my_pkmn)
        enemy_max_damage=max(
            [np.max(v) for v in enemy_damages.values()]
        )
        enemy_mean_damage=max(
            [np.mean(v) for v in enemy_damages.values()]
        )
        
    
        # Speed and HP
        my_speed = my_pkmn.stats["spe"]
        enemy_speed = enem_pkmn.stats["spe"]
        
        my_hp = math.floor(
            my_pkmn.stats["hp"] * my_pkmn.current_hp_fraction
        )
        enemy_hp = math.floor(
            enem_pkmn.stats["hp"] * enem_pkmn.current_hp_fraction
        )
        
        current_turn=battle.turn
        can_switch=(current_turn -self.last_switch_turn) >1
        
        
        # SPECIAL CASE: My Pokemon just fainted - choose best switch
        if my_pkmn.status == Status.FNT:
            switch_scores = []

            for move in all_moves:
                if not isinstance(move.order, Pokemon):
                    continue
                if move.order.fainted:
                    continue

                switch_pkmn = move.order
                switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)

                if switch_hp <= 0:
                    continue

                # Calculate damage opponent deals to this switch option
                switch_takes_damage = calc_damage(enem_pkmn, switch_pkmn)
                avg_damage_taken = max([np.mean(v) for v in switch_takes_damage.values()]) if switch_takes_damage else 999

                # Calculate damage this switch deals to opponent
                switch_deals_damage = calc_damage(switch_pkmn, enem_pkmn)
                avg_damage_dealt = max([np.mean(v) for v in switch_deals_damage.values()]) if switch_deals_damage else 0

                # Score based on:
                # 1. Minimize damage taken (as % of HP)
                # 2. Maximize damage dealt (as % of enemy HP)
                damage_taken_ratio = avg_damage_taken / switch_hp if switch_hp > 0 else 999
                damage_dealt_ratio = avg_damage_dealt / max(enemy_hp, 1)

                # Lower score is better (take less damage, deal more damage)
                score = damage_taken_ratio - (damage_dealt_ratio * 2)

                switch_scores.append({
                    'move': move,
                    'score': score,
                    'damage_taken': avg_damage_taken,
                    'damage_dealt': avg_damage_dealt,
                    'hp': switch_hp,
                    'name': switch_pkmn.species
                })

            # Sort by score (lower is better)
            switch_scores.sort(key=lambda x: x['score'])

            if len(switch_scores) > 0:
                best_switch = switch_scores[0]['move']
                return best_switch
            
        
        # 0.when hp is low 
        
        if enemy_hp<=enem_pkmn.stats["hp"]:
            
            killing_moves=[]
            
            for i,move in enumerate(all_moves):
                if isinstance(move.order,Pokemon):
                    move_damage=max_damages[i]
                    move_obj=move.order
                    # Check if this move can KO
                    if move_damage >= enemy_hp:
                        # Get move accuracy (default to 100 if True/None)
                        accuracy = move_obj.accuracy if move_obj.accuracy else 100
                        if accuracy is True:
                            accuracy = 100
                        
                        killing_moves.append({
                            'move': move,
                            'accuracy': accuracy,
                            'damage': move_damage
                        })
            
            # If we have multiple killing moves, pick the most accurate one
            if len(killing_moves) > 0:
                # Sort by accuracy (highest first), then by damage
                killing_moves.sort(key=lambda x: (-x['accuracy'], -x['damage']))
                return killing_moves[0]['move']
        
        
        # 1. if my hp is low but i can KO opponent with one hit 
        if best_damage>=enemy_hp:
            return best_move
        
        damage_ratio = enemy_mean_damage / max(best_damage, 1)  
        
        # If opponent is good against me (does 1.5x+ more damage), switch to best counter
        if can_switch and damage_ratio > 1.5:
            # Find best switch options
            switch_options = []
            
            for move in all_moves:
                if not isinstance(move.order, Pokemon):
                    continue
                if move.order.fainted:  # Don't switch to fainted Pokemon
                    continue
                    
                switch_pkmn = move.order
                switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
                switch_speed = switch_pkmn.stats["spe"]
                
                # Calculate damage taken by switch-in
                switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
                avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()])
                
                # Calculate damage given by switch-in
                my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
                avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()])
                
                # IMPORTANT: If switch Pokemon has low HP AND opponent is faster and can KO, skip it
                if switch_hp < avg_takedmg and enemy_speed > switch_speed:
                    continue  # Don't use this Pokemon, go to next option
                
                # Score: prefer Pokemon that take less damage and deal more damage
                # Lower score is better
                if switch_hp > 0:
                    score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
                else:
                    score = float('inf')
                
                switch_options.append({
                    'move': move,
                    'score': score,
                    'damage_given': avg_givedmg,
                    'damage_taken': avg_takedmg,
                    'hp': switch_hp
                })   
        
            switch_options.sort(key=lambda x: x['score'])
            if len(switch_options)>0:
                best_switch=switch_options[0]['move']
                self.last_switch_turn=current_turn
                return best_switch
        
        # PRIORITY 3: Enemy is faster and will KO us (but we can't KO them)
        if can_switch and enemy_speed > my_speed and enemy_mean_damage >= my_hp:
            # Find best switch options (same logic as above)
            switch_options = []
            
            for move in all_moves:
                if not isinstance(move.order, Pokemon):
                    continue
                if move.order.fainted:
                    continue
                    
                switch_pkmn = move.order
                switch_hp = math.floor(switch_pkmn.stats["hp"] * switch_pkmn.current_hp_fraction)
                switch_speed = switch_pkmn.stats["spe"]
                
                switch_pkmn_takedmg = calc_damage(enem_pkmn, switch_pkmn)
                avg_takedmg = max([np.mean(v) for v in switch_pkmn_takedmg.values()])
                
                my_switch_pkmn_givedmg = calc_damage(switch_pkmn, enem_pkmn)
                avg_givedmg = max([np.mean(v) for v in my_switch_pkmn_givedmg.values()])
                
                # Skip if switch Pokemon will get KO'd immediately
                if switch_hp < avg_takedmg and enemy_speed > switch_speed:
                    continue
                
                if switch_hp > 0:
                    score = (avg_takedmg / switch_hp) - (avg_givedmg / max(enemy_hp, 1))
                else:
                    score = float('inf')
                
                switch_options.append({
                    'move': move,
                    'score': score
                })
            
            switch_options.sort(key=lambda x: x['score'])
            
            if len(switch_options) > 0:
                best_switch = switch_options[0]['move']
                self.last_switch_turn = current_turn
                return best_switch
        
        # Default: use best attacking move
        return best_move
        
        
        
        

class AIPly3(RPly):
    # set team you want to use
    TEAM = VENUSAUR

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # initialize any variables here

    # define teampreview function

    def choose_move(self, battle):
        # Implement function here, currently returns strongest move
        return choose_move_strongest(battle)
        # old default
        return super().choose_move(battle) # random move

class AIPly4(RPly):
    # set team you want to use
    TEAM = PIKACHU

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # initialize any variables here

    # define teampreview function

    def choose_move(self, battle):
        # Implement function here, currently returns strongest move
        return choose_move_strongest(battle)
        # old default
        return super().choose_move(battle) # random move
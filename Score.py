import requests

# Made by b0b
# Important: this script is broken (it deletes one of the teams in event of ties) This was only for redundancy/verifying L-Train2022's script via a different method.

URL = "https://cdctf.duckdns.org"

def api_get(session, reason="subs", page=1, chall_id=""):
    match reason:
        case "subs":
            endpoint = f"submissions?page={page}"
        case "teams":
            endpoint = f"teams?page={page}"
        case "solves":
            endpoint = f"challenges/{chall_id}/solves"
        case "chals":
            endpoint = f"challenges"
        case "awards":
            endpoint = f"awards"
        case "hints":
            endpoint = f"hints"
        case _:
            print("Invalid API_GET")
            return -1

    r = session.get(
        f"{URL}/api/v1/{endpoint}",
        headers={"Content-Type": "application/json"},
    )
    return r.json()

def main():
    with open("secret", "r") as secret:
        TOKEN = secret.readline()
    s = requests.Session()
    s.headers.update({"Authorization": f"Token {TOKEN}"})

    #get teams
    team_list = {}
    setup_teams = api_get(s, "teams")
    for i in range(1, setup_teams['meta']['pagination']['pages'] + 1):
        raw_teams = api_get(s, "teams", i)
        for t in raw_teams['data']:
            team_list[t['id']] = {
                'name' : t['name'],
                'score' : 0,
                'FirstBloods' : 0,
                'SecondBloods' : 0,
                'ThirdBloods' : 0,
                'hints' : {
                    'count' : 0,
                    'points' : 0
                }
            }

    #get chals
    chal_list = {}
    setup_chals = api_get(s, "chals")
    for c in setup_chals['data']:
        if c['solves'] == 2:
            base_value = c['value'] - 10
        elif c['solves'] == 1:
            base_value = c['value'] - 15
        elif c['solves'] == 3:
            base_value = c['value'] - 5
        elif c['solves'] == 0:
            base_value = c['value'] - 15
        else:
            base_value = c['value'] 

        chal_list[c['id']] = base_value

    #get unlocked hints
    unlocks = api_get(s, "awards")
    for hint in unlocks['data']:
        date = hint['date']
        if "2025-09-21T03" not in date: #skipping those who did hints after 10 pm :/
            team_list[hint['team']]['hints']['count'] += 1
            team_list[hint['team']]['hints']['points'] += abs(hint['value'])

   #scoring per chal
    for chal, val in chal_list.items():
        chal = str(chal)
        solves = api_get(s, "solves", 1, chal)
        for i, solve in enumerate(solves['data']):
            score = val
            if int(chal) not in [151, 152, 195, 196, 197, 219]:
                if i ==0:
                    score += 15
                    team_list[solve['account_id']]['FirstBloods'] += 1
                    print(f"{team_list[solve['account_id']]['name']} Firstbloded {chal}")
                elif i == 1:
                    score += 10
                    team_list[solve['account_id']]['SecondBloods'] += 1
                elif i == 2:
                    score += 5
                    team_list[solve['account_id']]['ThirdBloods'] += 1
            team_list[solve['account_id']]['score'] += score

    #applying hint deductions
    for team in team_list:
        team_list[team]['score'] = team_list[team]['score'] - team_list[team]['hints']['points']

    #super duper sort mode: THIS PART DELETES TIES
    keys = list(team_list.keys())
    tmp = {team_list[i]['score'] : i for i in keys}
    pts = list(tmp.keys())
    pts.sort(reverse=True)
    sd = {i : tmp[i] for i in pts}
    vals = list(sd.values())
    sorted_teams = {i : team_list[i] for i in vals}

    i =1
    for team in sorted_teams:
        if i>10 and i < 20:
            print(f"{i}th place: {sorted_teams[team]['name']} - {sorted_teams[team]['score']} Points, FirstBloods: {sorted_teams[team]['FirstBloods']}, SecondBloods: {sorted_teams[team]['SecondBloods']}, ThirdBloods: {sorted_teams[team]['ThirdBloods']}")
        elif i%10 == 1:
            print(f"{i}st place: {sorted_teams[team]['name']} - {sorted_teams[team]['score']} Points, FirstBloods: {sorted_teams[team]['FirstBloods']}, SecondBloods: {sorted_teams[team]['SecondBloods']}, ThirdBloods: {sorted_teams[team]['ThirdBloods']}")
        elif i%10 == 2:
            print(f"{i}nd place: {sorted_teams[team]['name']} - {sorted_teams[team]['score']} Points, FirstBloods: {sorted_teams[team]['FirstBloods']}, SecondBloods: {sorted_teams[team]['SecondBloods']}, ThirdBloods: {sorted_teams[team]['ThirdBloods']}")
        elif i%10 == 3:
            print(f"{i}rd place: {sorted_teams[team]['name']} - {sorted_teams[team]['score']} Points, FirstBloods: {sorted_teams[team]['FirstBloods']}, SecondBloods: {sorted_teams[team]['SecondBloods']}, ThirdBloods: {sorted_teams[team]['ThirdBloods']}")
        else:
            print(f"{i}th place: {sorted_teams[team]['name']} - {sorted_teams[team]['score']} Points, FirstBloods: {sorted_teams[team]['FirstBloods']}, SecondBloods: {sorted_teams[team]['SecondBloods']}, ThirdBloods: {sorted_teams[team]['ThirdBloods']}")
        i+=1

if __name__ == "__main__":
    main()
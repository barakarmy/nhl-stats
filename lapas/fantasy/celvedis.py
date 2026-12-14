# NHL stats – lapas/fantasy/celvedis.py: How to start /getting-started (kopš v1.1.83).
# Ceļvedis iesācējam: 3 soļi (punkti, komanda, ikdiena), kura lapa kam domāta, galvenie jēdzieni, krāsas un čipi, saīsinājumi A–Z, BUJ.
# Saīsinājumu paskaidrojumi ņemti no FAN_KOL_PASK / FAN_STATUSA_PASK (fantasy_kopigie.py) – tabulās un šeit tie paši teksti.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_GD_CSS = """<style>
.fn-gd-soli { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 4px 0 6px; }
@media (max-width: 900px) { .fn-gd-soli { grid-template-columns: 1fr; } }
.fn-gd-sol { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 16px 18px; box-shadow: var(--d-kart-ena); }
.fn-gd-nr { width: 30px; height: 30px; border-radius: 10px; display: grid; place-items: center; font: 800 15px 'Inter', sans-serif;
  background: rgba(34,211,238,.16); color: var(--d-c); margin-bottom: 10px; }
.fn-gd-sol h4 { margin: 0 0 6px !important; padding: 0 !important; font-size: 16px !important; font-weight: 800 !important; color: var(--d-t) !important; }
.fn-gd-sol p, .fn-gd-sol li, .fn-gd-t p, .fn-gd-t li { font-size: 14px; line-height: 1.55; color: var(--d-d); margin: 0 0 6px; }
.fn-gd-sol ul, .fn-gd-t ul { margin: 4px 0 0; padding-left: 18px; }
.fn-gd-sol b, .fn-gd-t b { color: var(--d-t); }
.fn-gd-sol code, .fn-gd-t code { font-size: 12.5px; padding: 1px 5px; border-radius: 6px; background: rgba(148,163,184,.14); color: var(--d-t); }
.fn-gd-lapas { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 900px) { .fn-gd-lapas { grid-template-columns: 1fr; } }
.fn-gd-l { border: 1px solid var(--d-b); border-radius: 14px; padding: 12px 14px; background: rgba(148,163,184,.05); }
.fn-gd-l .g { font-size: 10.5px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--d-c); }
.fn-gd-l .n { font-size: 15px; font-weight: 800; color: var(--d-t); margin: 2px 0 4px; }
.fn-gd-l .a { font-size: 13.5px; line-height: 1.5; color: var(--d-d); }
.fn-gd-l .k { font-size: 12.5px; color: var(--d-t); margin-top: 6px; } .fn-gd-l .k::before { content: "When: "; color: var(--d-c); font-weight: 700; }
.fn-gd-v { display: grid; grid-template-columns: minmax(110px, auto) minmax(0, 1fr); gap: 8px 14px; align-items: start; font-size: 14px; }
.fn-gd-v > dt { font-weight: 800; color: var(--d-t); white-space: nowrap; }
.fn-gd-v > dd { margin: 0; color: var(--d-d); line-height: 1.5; }
.fn-gd-v > dt .fn-op, .fn-gd-v > dt .fn-ro, .fn-gd-v > dt .fn-pl { margin-right: 4px; }
.fn-gd-gl { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 28px; }
@media (max-width: 900px) { .fn-gd-gl { grid-template-columns: 1fr; } }
.fn-gd-gl > div { display: grid; grid-template-columns: 92px minmax(0, 1fr); gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--d-b); font-size: 13.5px; }
.fn-gd-gl b { color: var(--d-t); } .fn-gd-gl span { color: var(--d-d); line-height: 1.45; }
.fn-gd-gl > .fn-gd-gr { display: block; grid-column: 1 / -1; border: 0; padding: 0; font-size: 11px; font-weight: 800; letter-spacing: .14em;
  text-transform: uppercase; color: var(--d-c); margin: 16px 0 2px; }
@media (max-width: 640px) {
  .fn-gd-v { grid-template-columns: 1fr; gap: 2px; } .fn-gd-v > dd { margin-bottom: 10px; } .fn-gd-v > dt { white-space: normal; }
  .fn-gd-gl > div { grid-template-columns: 76px minmax(0, 1fr); } }
.fn-gd-pad { background: rgba(34,211,238,.07); border: 1px solid var(--d-b); border-radius: 14px; padding: 12px 14px; font-size: 14px; color: var(--d-t); margin: 10px 0 4px; }
</style>"""

# saīsinājumi pa grupām (teksti tabulās – FAN_KOL_PASK; šeit papildināti ar pozīcijām un vārtsargu punktiem)
FAN_GD_SAISIN = [
    ("Positions & lineup slots", [
        ("C", "Center."), ("LW", "Left wing."), ("RW", "Right wing."), ("F", "Forward slot – any C, LW or RW can play here."),
        ("D", "Defenseman."), ("G", "Goalie."), ("UTIL", "Utility slot – any skater (forward or defenseman)."),
        ("BE", "Bench – players there score no points that day."), ("IR", "Injured reserve slot – an injured player there does not take a roster spot."),
    ]),
    ("Skater stats", [
        ("GP", FAN_KOL_PASK["GP"]), ("G", FAN_KOL_PASK["G"]), ("A", FAN_KOL_PASK["A"]), ("PPP", FAN_KOL_PASK["PPP"]),
        ("SHP", "Shorthanded points – goals and assists while his team is a man down."), ("SOG", FAN_KOL_PASK["SOG"]),
        ("HIT", FAN_KOL_PASK["HIT"]), ("BLK", FAN_KOL_PASK["BLK"]), ("+/-", "Plus / minus – goals for minus goals against while he is on the ice (5v5 and shorthanded)."),
        ("PIM", "Penalty minutes."), ("TOI", FAN_KOL_PASK["TOI"]),
    ]),
    ("Goalie stats", [
        ("GS", FAN_KOL_PASK["GS"]), ("W", FAN_KOL_PASK["W"]), ("OTL", "Overtime / shootout losses."), ("GA", "Goals against."),
        ("SV", "Saves."), ("SV %", FAN_KOL_PASK["SV %"]), ("GAA", FAN_KOL_PASK["GAA"]), ("SO", FAN_KOL_PASK["SO"]),
        ("Start share", FAN_KOL_PASK["Start share"]), ("Proj starts", FAN_KOL_PASK["Proj starts"]),
    ]),
    ("Fantasy numbers", [
        ("FP", "Fantasy points – stats × the points your league gives for them (Scoring button)."),
        ("FP/G", FAN_KOL_PASK["FP/G"]), ("Proj", FAN_KOL_PASK["Proj"]), ("Rost %", FAN_KOL_PASK["Rost %"]), ("7d", FAN_KOL_PASK["7d"]),
        ("Starts", FAN_KOL_PASK["Starts"]), ("Bench", FAN_KOL_PASK["Bench"]), ("Light", FAN_KOL_PASK["Light"]),
        ("ROS", "Rest of season – from today to the end of the regular season."), ("ROS FP/G", FAN_KOL_PASK["ROS FP/G"]),
        ("ROS pts", FAN_KOL_PASK["ROS pts"]), ("Luck adj.", FAN_KOL_PASK["Luck adj."]),
    ]),
    ("Luck & underlying numbers", [
        ("xG", FAN_KOL_PASK["xG"] + " Shows how many goals his chances were worth."), ("ixG/60", FAN_KOL_PASK["ixG/60"]),
        ("G − xG", FAN_KOL_PASK["G − xG"]), ("Sh %", FAN_KOL_PASK["Sh %"]), ("PDO", FAN_KOL_PASK["PDO"]),
    ]),
    ("Injury status", [(k, v) for k, v in FAN_STATUSA_PASK.items()]),
]


def lapa_fan_celvedis():
    e = _html.escape
    fan_galva("How to start", "New here? Three steps to set up your team, what every page is for, and what all the abbreviations mean.")
    st.markdown(FAN_GD_CSS, unsafe_allow_html=True)

    # ---- 1. trīs soļi
    st.markdown('<div class="fn-sar-v">Set up in 3 steps</div>', unsafe_allow_html=True)
    p = FAN_PUNKTI_NOKL
    g = FAN_GPUNKTI_NOKL
    st.markdown(
        '<div class="fn-gd-soli">'
        '<div class="fn-gd-sol"><div class="fn-gd-nr">1</div><h4>Add your team</h4>'
        '<p>Open <b>My team</b> → <b>Team settings</b>. Two ways:</p><ul>'
        '<li><b>ESPN league</b> – type your <b>League ID</b>: the number after <code>leagueId=</code> in your league\'s web address '
        '(e.g. <code>…/league?leagueId=1048213</code>), then choose your team. Roster, lineup slots, scoring and which players are '
        'taken in your league load by themselves.</li>'
        '<li>The league must be <b>public</b>: in ESPN – League → Settings → Basic settings → "Make league viewable to public" → Yes.</li>'
        '<li><b>Enter roster by hand</b> (Yahoo, Sleeper, private leagues) – start typing a name and pick your players, then set the lineup '
        'slots (how many C, LW, RW, F, D, UTIL, G and bench spots your league has).</li></ul></div>'
        '<div class="fn-gd-sol"><div class="fn-gd-nr">2</div><h4>Check your scoring</h4>'
        '<p>Every number here – FP/G, projections, best adds – uses <b>your</b> scoring. An ESPN league brings it along; otherwise press '
        '<b>Scoring</b> on any page and type the points your league gives.</p>'
        f'<p>Default (ESPN standard): goal {p["g"]:g}, assist {p["a"]:g}, PPP {p["ppp"]:g}, SHP {p["shp"]:g}, shot {p["sog"]:g}, '
        f'hit {p["hit"]:g}, block {p["blk"]:g}. Goalies: win {g["w"]:g}, goal against {g["ga"]:g}, save {g["sv"]:g}, '
        f'shutout {g["so"]:g}, OT loss {g["otl"]:g}.</p>'
        '<p>Everything is saved <b>in this browser</b> – on another phone or computer set it up once more.</p></div>'
        '<div class="fn-gd-sol"><div class="fn-gd-nr">3</div><h4>Use it every day</h4><ul>'
        '<li><b>Morning:</b> Overview – this week\'s light nights, top adds, goalie starts.</li>'
        '<li><b>My team:</b> who fits your lineup each day, how many slots stay empty and the best free agents to fill them.</li>'
        '<li><b>Before the waiver deadline:</b> Waiver wire and Streamers.</li>'
        '<li><b>Evening:</b> Goalie streams – confirmed starters update every 30 minutes.</li></ul></div>'
        '</div>', unsafe_allow_html=True)
    lp = fan_lapa_pec_url("my-team")
    if lp is not None:
        with st.container(key="fn_saite_gd_start"):
            st.page_link(lp, label="Go to My team and set up ›")
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 2. kura lapa kam
    lapas = [
        ("Overview", "Fantasy overview", "fantasy", "The whole week on one screen: games tonight, light nights, 4-game teams, best pickups, "
         "streamers, goalie starts and trade targets. With your team set up – also your week.", "Daily, first stop."),
        ("My team", "Roster optimizer", "my-team", "Puts your best players (by FP/G) into the lineup day by day. Shows usable starts, games stuck "
         "on the bench, open slots and which free agents fill those slots best, plus drop / add swap ideas.", "Daily and before adding anyone."),
        ("My team", "Player card", "player-card", "Any skater: season, last 30 and 14 days, trend, this week's games and signals. "
         "Tap any player's name in a table to open it.", "When you are unsure about one player."),
        ("Pickups", "Waiver wire", "waivers", "The best free agents with your scoring. With an ESPN league – only players not taken in your "
         "league; otherwise players rostered in few ESPN leagues (≤ 40% by default).", "Long-term adds."),
        ("Pickups", "Streamers", "streamers", "Free agents whose teams play the most games and the softest opponents this week – pick up for a few "
         "days, then drop.", "Start of the week and before light nights."),
        ("Pickups", "Goalie streams", "goalie-streams", "Goalies on waivers with the most projected starts and easy opponents.", "Evening before games."),
        ("Trade", "Buy low · Sell high", "trade-targets", "Rostered players scoring far below (buy) or above (sell) what their chances are worth "
         "(G − xG, shooting %, PDO).", "When planning a trade."),
        ("Trade", "Trade analyzer", "trade-analyzer", "Put players on both sides. Compares rest-of-season value (form, luck, games left) and what "
         "the trade does to your lineup this week and next.", "Before you accept or send a trade."),
        ("Schedule", "Weekly schedule", "weekly-schedule", "Every team's games this week and the next two, light nights and easy matchups.",
         "Planning streamers and goalie starts."),
    ]
    h = "".join(f'<div class="fn-gd-l"><div class="g">{e(gr)}</div><div class="n">{e(n)}</div><div class="a">{e(a)}</div>'
                f'<div class="k">{e(k)}</div></div>' for gr, n, _u, a, k in lapas)
    fan_bloks("gd_lapas", "Which page is for what", None, "", f'<div class="fn-gd-lapas" style="margin-top:8px">{h}</div>')
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 3. galvenie jēdzieni
    jed = [
        ("Fantasy points", "Each stat is worth points in your league (Scoring). FP/G – points per game – is the main number on every page: "
         "it lets you compare a defenseman who blocks shots with a forward who scores."),
        ("Light night", f"A day with ≤ {FAN_VIEGLA_NAKTS} NHL games. Most fantasy teams then have empty lineup slots, so a player who plays "
         "that night almost always counts. Marked with ● and a green underline."),
        ("Open slot", "A lineup spot with nobody playing that day – lost points. My team counts them and suggests who fills them."),
        ("Bench game", "Your player plays, but all his slots are already taken by better players – his points do not count."),
        ("Streaming", "Adding a free agent for a few days because his team plays a lot (or on light nights), then dropping him for the next one."),
        ("Buy low / sell high", "Goals follow chances over time. A player with far fewer goals than his xG (G − xG below zero) is likely to heat up – "
         "buy him cheap. Far more goals than xG – likely to cool off – sell while his value is high."),
        ("Rest of season (ROS)", "Value from today to the end of the season: recent form mixed with the season, corrected for luck, × games left."),
    ]
    h = '<dl class="fn-gd-v" style="margin-top:8px">' + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in jed) + "</dl>"
    fan_bloks("gd_jed", "Key ideas", None, "", h)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 4. krāsas un čipi (tie paši elementi, kas tabulās)
    kr = [
        ('<span class="fn-op z">BOS</span>', "Easy opponent – allows many goals (for goalies: scores few)."),
        ('<span class="fn-op s">BOS</span>', "Tough opponent – allows few goals (for goalies: scores many). No colour – average."),
        ('<span class="fn-op">@BOS</span>', "@ – away game; without @ – home game."),
        ('<span class="fn-op vg">BOS</span>', "Green underline / ● – light night."),
        ('<span class="fn-ro st">BOS</span>', "My team: he starts – fits an open lineup slot that day."),
        ('<span class="fn-ro bn">BOS</span>', "My team: he plays but sits on the bench – no open slot."),
        ('<span class="fn-ro ns">BOS</span>', "My team: goalie not expected to start."),
        ('<span class="fn-ro out">BOS</span>', "My team: injured – will not play."),
        ('<span class="fn-pl o">3</span>', "My team, row Open slots: empty lineup spots that day."),
        ('<span class="fn-pl cy">4</span> <span class="fn-pl s">2</span>', "Schedule, GP: 4+ games this week (good) / 2 or fewer (bad)."),
        (fan_statuss_html("DAY_TO_DAY") + fan_statuss_html("INJURY_RESERVE"), "Injury status – tap or hover it for the explanation (IR, OUT, DTD, SUSP)."),
    ]
    h = '<dl class="fn-gd-v" style="margin-top:8px">' + "".join(f"<dt>{a}</dt><dd>{e(b)}</dd>" for a, b in kr) + "</dl>"
    fan_bloks("gd_kr", "Colours and badges", None, "", h)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 5. saīsinājumi
    h = '<div class="fn-gd-gl">'
    for gr, rr in FAN_GD_SAISIN:
        h += f'<div class="fn-gd-gr">{e(gr)}</div>' + "".join(f"<div><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in rr)
    h += "</div>"
    fan_bloks("gd_sais", "Abbreviations", None, "", h)
    st.markdown('<div class="fn-gd-pad">Tip: in every table a header with a dotted underline explains itself – hover it with the mouse, '
                'or tap it on a phone (the explanation appears at the bottom of the screen).</div>', unsafe_allow_html=True)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    # ---- 6. BUJ
    buj = [
        ("My ESPN league does not load", "Check the League ID (only the number) and that the league is public: League → Settings → "
         "Basic settings → \"Make league viewable to public\". Private leagues need a login, which this site does not ask for – enter your "
         "roster by hand instead."),
        ("I play on Yahoo, Sleeper or Fantrax", "Use Enter roster by hand and set your scoring with the Scoring button. Free agents are then "
         "judged by ESPN rostered % (≤ 40% by default) instead of your own league."),
        ("When does the data update?", "Stats and ESPN rostered % – every morning; confirmed goalies – every 30 minutes in the evening. "
         "Stats run through yesterday's games."),
        ("My team is gone", "Settings are stored in your browser. A different browser or phone, private mode or clearing site data starts "
         "from zero – set up the team again (with ESPN it takes 10 seconds)."),
        ("Tables move sideways by themselves", "On phones a table nudges once to show there are more columns. You can turn it off in "
         "Settings (gear button at the top)."),
    ]
    h = '<dl class="fn-gd-v" style="margin-top:8px">' + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in buj) + "</dl>"
    fan_bloks("gd_buj", "Questions", None, "", h)

# NHL stats – lapas/fantasy.py: sadaļa Fantasy (kopš v1.1.73; rīki tiks pievienoti pēc maketiem).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

def lapa_fantasy():
    e = _html.escape
    st.markdown(lapas_galva("Fantasy", "Fantasy hockey", "Tools for your fantasy league – built from the same data as the stats pages"),
                unsafe_allow_html=True)
    riki = [("Waiver pickups", "Best available players for next week: form, shots, ice time, schedule and ESPN rostered %."),
            ("Streamers", "Players to stream for the rest of this week – most games and the softest opponents."),
            ("Goalie streams", "Projected starts, opponent offense and save % for goalies on waivers."),
            ("Buy low / Sell high", "Trade targets from goals vs expected goals: who is due and who is running hot."),
            ("Weekly schedule", "Games per team this week and next, with easy and tough matchups highlighted.")]
    st.markdown('<div class="kt-kk" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">' + "".join(
        f'<div class="kt-k"><div class="kt-ku">Coming soon</div><div class="kt-kn" style="font-size:20px;white-space:normal">{e(n_)}</div>'
        f'<div class="kt-ka">{e(a_)}</div></div>' for n_, a_ in riki) + "</div>", unsafe_allow_html=True)

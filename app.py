        format_func=transport_label,
        index=None,
        placeholder="Select your transport"
    )

    if transport_code is None:

        st.caption(
            "Choose a transport mode to continue."
        )

        st.stop()

    selected_factor = factor_map[transport_code]
    basis = selected_factor["basis"]

    c1, c2 = st.columns(2)

    with c1:

        one_way_km = st.number_input(
            "One-way commuting distance (km)",
            min_value=0.01,
            max_value=150.0,
            value=10.0,
            step=0.5,
            format="%.2f"
        )

    with c2:

        days_per_week = st.number_input(
            "Commuting days per week",
            min_value=1,
            max_value=7,
            value=5,
            step=1
        )

    occupants = 1
    other_description = None

    if basis == "vehicle":

        max_occupants = (
            2
            if transport_code == "two_wheeler_petrol"
            else 7
        )

        occupants = st.number_input(
            "Number of people in vehicle",
            min_value=1,

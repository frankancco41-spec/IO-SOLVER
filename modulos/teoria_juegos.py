
import numpy as np
import pandas as pd
import streamlit as st


def render_teoria_juegos():
    st.title("Teoría de Juegos")
    st.caption("Análisis de estrategias, matrices de pagos y equilibrio de Nash")

    if st.button("← Volver al inicio", key="volver_teoria_juegos"):
        st.session_state["modulo_activo"] = "Inicio"
        st.rerun()

    st.markdown("""
    ### Juego de dos jugadores de suma cero

    - **Jugador A (filas):** busca maximizar su pago.
    - **Jugador B (columnas):** busca minimizar el pago de A.
    - Cada celda representa el pago de A. El pago de B es su opuesto.
    """)

    filas = st.number_input(
        "Número de estrategias del jugador A",
        min_value=2, max_value=8, value=3, step=1,
        key="tj_filas"
    )
    columnas = st.number_input(
        "Número de estrategias del jugador B",
        min_value=2, max_value=8, value=3, step=1,
        key="tj_columnas"
    )

    forma = (int(filas), int(columnas))

    if st.session_state.get("tj_forma") != forma:
        st.session_state["tj_forma"] = forma
        st.session_state["tj_matriz"] = pd.DataFrame(
            np.zeros(forma),
            index=[f"A{i+1}" for i in range(forma[0])],
            columns=[f"B{j+1}" for j in range(forma[1])]
        )

    st.subheader("1. Matriz de pagos")
    st.write("Edita los valores de las celdas según el problema que deseas analizar.")

    matriz_df = st.data_editor(
        st.session_state["tj_matriz"],
        num_rows="fixed",
        use_container_width=True,
        key="tj_editor"
    )

    if st.button("Analizar juego", type="primary"):
        try:
            matriz = matriz_df.to_numpy(dtype=float)

            if not np.isfinite(matriz).all():
                raise ValueError("Todos los pagos deben ser números finitos.")

            # Mínimo de cada fila: peor resultado de A para cada estrategia.
            minimos_filas = matriz.min(axis=1)

            # Máximo de cada columna: peor resultado de B en cada estrategia.
            maximos_columnas = matriz.max(axis=0)

            maximin = float(minimos_filas.max())
            minimax = float(maximos_columnas.min())

            estrategias_a = [
                matriz_df.index[i]
                for i, valor in enumerate(minimos_filas)
                if np.isclose(valor, maximin)
            ]

            estrategias_b = [
                matriz_df.columns[j]
                for j, valor in enumerate(maximos_columnas)
                if np.isclose(valor, minimax)
            ]

            st.subheader("2. Resultados")

            c1, c2 = st.columns(2)
            c1.metric("Criterio maximin de A", f"{maximin:g}")
            c2.metric("Criterio minimax de B", f"{minimax:g}")

            st.write(
                "**Mejores estrategias conservadoras de A:** "
                + ", ".join(estrategias_a)
            )
            st.write(
                "**Mejores estrategias conservadoras de B:** "
                + ", ".join(estrategias_b)
            )

            st.subheader("3. Equilibrio de Nash en estrategias puras")

            if np.isclose(maximin, minimax):
                st.success(
                    f"Existe un punto de silla. El valor del juego es "
                    f"{maximin:g}."
                )
                puntos = []
                for i in range(matriz.shape[0]):
                    for j in range(matriz.shape[1]):
                        if (
                            np.isclose(matriz[i, j], matriz[i, :].max())
                            and np.isclose(matriz[i, j], matriz[:, j].min())
                        ):
                            puntos.append(
                                f"A elige {matriz_df.index[i]} y "
                                f"B elige {matriz_df.columns[j]} "
                                f"(pago de A: {matriz[i, j]:g})"
                            )

                for punto in puntos:
                    st.write("- " + punto)
            else:
                st.warning(
                    "No existe equilibrio de Nash en estrategias puras "
                    "para este juego de suma cero. Puede ser necesario "
                    "analizar estrategias mixtas."
                )

            st.subheader("4. Tabla de análisis")
            resumen = pd.DataFrame({
                "Estrategia de A": matriz_df.index,
                "Pago mínimo de A": minimos_filas,
                "¿Alcanza el maximin?": [
                    "Sí" if np.isclose(v, maximin) else "No"
                    for v in minimos_filas
                ]
            })
            st.dataframe(resumen, use_container_width=True, hide_index=True)

            st.write("**Máximo de cada columna (minimax de B):**")
            st.dataframe(
                pd.DataFrame({
                    "Estrategia de B": matriz_df.columns,
                    "Pago máximo de A": maximos_columnas
                }),
                use_container_width=True,
                hide_index=True
            )

            st.info(
                "Interpretación: maximin indica el mejor pago mínimo que "
                "puede garantizar A. Minimax indica el menor de los pagos "
                "máximos que B puede permitir. Si coinciden, existe un "
                "punto de silla y un equilibrio en estrategias puras."
            )

        except (ValueError, TypeError) as error:
            st.error(f"No se pudo analizar la matriz: {error}")

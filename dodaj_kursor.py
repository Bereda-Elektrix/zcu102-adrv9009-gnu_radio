def dodaj_kursor(fig, axes):
    adnotacja = None

    def onclick(event):
        nonlocal adnotacja

        if event.inaxes not in axes:
            return

        if event.xdata is None or event.ydata is None:
            return

        # Usuń poprzedni opis
        if adnotacja is not None:
            adnotacja.remove()

        x = event.xdata
        y = event.ydata

        # Punkt
        adnotacja = event.inaxes.annotate(
            f"({x:.0f}, {y:.1f})",
            xy=(x, y),
            xytext=(10, 15),
            textcoords="offset points",
            bbox=dict(boxstyle="round", fc="yellow", alpha=0.8),
            arrowprops=dict(arrowstyle="->")
        )

        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("button_press_event", onclick)
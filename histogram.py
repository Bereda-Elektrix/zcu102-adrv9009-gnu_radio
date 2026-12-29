import numpy as np

def histogram_gauss(ax, dane, tytul):
#Podstawowe statystyki
    mu = np.mean(dane)
    sigma = np.std(dane) 

#Histogram
    ax.hist(dane, bins=40, density=True, alpha=0.6, label="Histogram")

# Os X dla krzywej Gaussa
    x = np.linspace(np.min(dane), np.max(dane, 500)) 

# Krzywa Gaussa

    gauss = (1/(sigma *np.sqrt(2*np.pi)) * np.exp(-0.5 * ((x - mu)/sigma)**2 ))

    ax.plot(x, gauss, linewidth=2, label="Gauss")
# średnia
    ax.axvline(mu, linestyle="--", label=f"mu ={mu:.2f}")

    ax.set_title(tytul)
    ax.set_xlabel("Wartosc")
    ax.set_ylabel("Gestosc")
    ax.grid(True)

# Wypisanie statystyk
    print(f"\n{tytul}")
    print(f"Srednia: {mu:.3f}")
    print(f"STD: {sigma:.3f}")
    print(f"MIN: {np.min(dane):.3f}")
    print(f"MAX: {np.max(dane):.3f}")
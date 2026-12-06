"""
Task 1.3: Estimate the fractal dimension from ensembles of DLA clusters.

For random-site and R+1-circle starts, accumulate M independent clusters,
plot the visit-frequency grids, and fit m(r) proportional to r**Df up to
0.8 of the final mass. Bootstrap resampling estimates the uncertainty.
"""

from time import process_time

import matplotlib.pyplot as plt
import numpy as np

from dla_core import StartMode, simulate_dla


L = 200
N = 1000
M = 50
BOOTSTRAP_SAMPLES = 500
RANDOM_SEED = 42
START_MODES: tuple[StartMode, ...] = ("random", "circle")


def run_ensemble(start_mode: StartMode) -> tuple[np.ndarray, np.ndarray, float]:
    """Simulate M clusters and return their grids, accumulated grid, and CPU time."""
    clusters = np.zeros((M, L + 1, L + 1), dtype=bool)
    start_cpu = process_time()

    for run in range(M):
        clusters[run] = simulate_dla(
            L=L,
            n_walkers=N,
            start_mode=start_mode,
            random_seed=RANDOM_SEED + run,
        )

    cpu_seconds = process_time() - start_cpu
    accumulated = clusters.sum(axis=0, dtype=np.uint16)
    return clusters, accumulated, cpu_seconds


def radial_mass(accumulated: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return integer radii and cumulative mass, using periodic distances."""
    size = accumulated.shape[0]
    center = size // 2
    coordinates = np.arange(size)
    dx = np.abs(coordinates - center)
    periodic_dx = np.minimum(dx, size - dx)
    distance = np.hypot(periodic_dx[:, None], periodic_dx[None, :])

    radii = np.arange(1, int(np.ceil(distance.max())) + 1)
    masses = np.array(
        [accumulated[distance <= radius].sum() for radius in radii],
        dtype=float,
    )
    return radii.astype(float), masses


def fit_dimension(
    radii: np.ndarray, masses: np.ndarray, final_mass: float
) -> tuple[float, float, np.ndarray]:
    """Fit log(m) = intercept + Df*log(r) in the prescribed initial range."""
    fit_mask = (masses > 0) & (masses <= 0.8 * final_mass)
    if np.count_nonzero(fit_mask) < 2:
        raise ValueError("Too few radial-mass points for a power-law fit")

    slope, intercept = np.polyfit(np.log(radii[fit_mask]), np.log(masses[fit_mask]), 1)
    return float(slope), float(intercept), fit_mask


def bootstrap_dimension(
    clusters: np.ndarray, rng: np.random.Generator
) -> np.ndarray:
    """Estimate Df uncertainty by resampling whole clusters with replacement."""
    dimensions = []
    for _ in range(BOOTSTRAP_SAMPLES):
        indices = rng.integers(0, M, size=M)
        accumulated = clusters[indices].sum(axis=0, dtype=np.uint16)
        radii, masses = radial_mass(accumulated)
        try:
            dimension, _, _ = fit_dimension(radii, masses, M * (N + 1))
        except ValueError:
            continue
        dimensions.append(dimension)

    if len(dimensions) < 2:
        raise ValueError("Not enough valid bootstrap fits to estimate uncertainty")
    return np.asarray(dimensions)


def main() -> None:
    results = {}
    for mode in START_MODES:
        clusters, accumulated, cpu_seconds = run_ensemble(mode)
        radii, masses = radial_mass(accumulated)
        final_mass = M * (N + 1)
        dimension, intercept, fit_mask = fit_dimension(radii, masses, final_mass)
        bootstrap = bootstrap_dimension(
            clusters, np.random.default_rng(RANDOM_SEED + 100_000)
        )
        error = float(bootstrap.std(ddof=1))

        results[mode] = (accumulated, radii, masses, dimension, intercept, fit_mask)
        print(
            f"{mode:>6} starts: Df = {dimension:.3f} ± {error:.3f} "
            f"(bootstrap SD), CPU time = {cpu_seconds:.2f} s"
        )

    fig, axes = plt.subplots(1, 2, figsize=(11, 5), constrained_layout=True)
    for axis, mode in zip(axes, START_MODES):
        accumulated = results[mode][0]
        image = axis.imshow(
            accumulated, origin="lower", cmap="magma", interpolation="nearest"
        )
        axis.set_title(f"{mode.capitalize()} starts, M={M}")
        axis.set_xlabel("x")
        axis.set_ylabel("y")
        fig.colorbar(image, ax=axis, label="Clusters visiting cell")

    fig.savefig("task_1.3_heatmaps.png", dpi=300, bbox_inches="tight")

    fig, axis = plt.subplots(figsize=(7, 5), constrained_layout=True)
    for mode in START_MODES:
        _, radii, masses, dimension, intercept, fit_mask = results[mode]
        axis.loglog(radii, masses, "o-", markersize=3, label=f"{mode} starts")
        fit_radii = radii[fit_mask]
        fit_masses = np.exp(intercept) * fit_radii**dimension
        axis.loglog(
            fit_radii,
            fit_masses,
            "--",
            label=f"{mode} fit: Df={dimension:.3f}",
        )

    axis.set_xlabel("Radius r")
    axis.set_ylabel("Mass m(r)")
    axis.set_title("Radial mass and fitted fractal dimensions")
    axis.legend()
    fig.savefig("task_1.3_radial_mass_fit.png", dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()

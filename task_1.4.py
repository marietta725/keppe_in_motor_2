"""
Task 1.4: Animate walkers as they move and attach to a DLA cluster.

Two short demonstration movies are produced: one with random grid starts and
one with dynamic R+1 circle starts. Only a sample of walkers is animated so
the GIFs stay compact and focus on the individual walks and attachments.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
import numpy as np

from dla_core import FrameCallback, StartMode, simulate_dla


L = 100
N_WALKERS = 1000
ANIMATED_WALKERS = 20
RANDOM_SEED = 42
FRAME_STRIDE = 10
MAX_FRAMES_PER_WALKER = 50
FPS = 40


def save_animation(start_mode: StartMode, output_path: Path) -> None:
    """Simulate and save a GIF for one walker insertion strategy."""
    fig, axis = plt.subplots(figsize=(6, 6))
    initial_grid = np.zeros((L + 1, L + 1), dtype=bool)
    image = axis.imshow(
        initial_grid, origin="lower", cmap="Greys", vmin=0, vmax=1,
        interpolation="nearest"
    )
    walker_marker, = axis.plot([], [], "o", color="crimson", markersize=5)
    axis.set_xlim(-0.5, L + 0.5)
    axis.set_ylim(-0.5, L + 0.5)
    axis.set_xlabel("x")
    axis.set_ylabel("y")
    axis.set_title(f"DLA walker: {start_mode} start")

    def draw_frame(
        cluster: np.ndarray, walker_position: tuple[int, int] | None
    ) -> None:
        image.set_data(cluster)
        if walker_position is None:
            walker_marker.set_data([], [])
        else:
            x, y = walker_position
            walker_marker.set_data([y], [x])
        writer.grab_frame()

    writer = PillowWriter(fps=FPS)
    with writer.saving(fig, str(output_path), dpi=90):
        simulate_dla(
            L=L,
            n_walkers=N_WALKERS,
            start_mode=start_mode,
            random_seed=RANDOM_SEED,
            frame_callback=draw_frame,
            n_animated_walkers=ANIMATED_WALKERS,
            frame_stride=FRAME_STRIDE,
            max_frames_per_walker=MAX_FRAMES_PER_WALKER,
        )
    plt.close(fig)
    print(f"Saved {output_path}")


def main() -> None:
    save_animation("random", Path("task_1.4_random_start.gif"))
    save_animation("circle", Path("task_1.4_circle_start.gif"))


if __name__ == "__main__":
    main()

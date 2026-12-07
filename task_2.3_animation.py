"""Create 3D DLA animations for random and dynamic-sphere starts."""

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
import numpy as np

from dla_core_3d import FrameCallback3D, StartMode3D, simulate_dla_3d


L = 40
N_WALKERS = 500
ANIMATED_WALKERS = 8
FRAME_STRIDE = 100
MAX_FRAMES_PER_WALKER = 8
ATTACHMENT_STRIDE = 5
RANDOM_SEED = 42
FPS = 8
DPI = 65


@dataclass
class Frame:
    cluster: np.ndarray
    walker: tuple[int, int, int] | None


def save_animation(start_mode: StartMode3D) -> None:
    frames: list[Frame] = []

    def collect_frame(cluster: np.ndarray, walker: tuple[int, int, int] | None) -> None:
        frames.append(Frame(cluster.copy(), walker))

    final_cluster = simulate_dla_3d(
        L=L,
        n_walkers=N_WALKERS,
        start_mode=start_mode,
        random_seed=RANDOM_SEED,
        frame_callback=collect_frame,
        n_animated_walkers=ANIMATED_WALKERS,
        frame_stride=FRAME_STRIDE,
        max_frames_per_walker=MAX_FRAMES_PER_WALKER,
        attachment_stride=ATTACHMENT_STRIDE,
    )
    print(f"{start_mode} starts: {int(final_cluster.sum())} particles, {len(frames)} frames")

    fig = plt.figure(figsize=(5, 5))
    axis = fig.add_subplot(111, projection="3d")
    axis.set_xlim(0, L + 1)
    axis.set_ylim(0, L + 1)
    axis.set_zlim(0, L + 1)
    axis.set_box_aspect((1, 1, 1))
    axis.set_xlabel("x")
    axis.set_ylabel("y")
    axis.set_zlabel("z")
    axis.view_init(elev=24, azim=35)
    walker_artist = axis.scatter([], [], [], s=22, c="crimson", depthshade=False)
    voxel_artists = []

    def draw(index: int):
        nonlocal voxel_artists
        for artist in voxel_artists:
            artist.remove()
        frame = frames[index]
        voxel_artists = list(axis.voxels(
            frame.cluster,
            facecolors="orange",
            edgecolors="darkorange",
            linewidth=0.15,
        ).values())
        if frame.walker is None:
            walker_artist._offsets3d = ([], [], [])
            axis.set_title(f"{start_mode.capitalize()} starts: cluster growth")
        else:
            x, y, z = frame.walker
            walker_artist._offsets3d = ([x], [y], [z])
            axis.set_title(f"{start_mode.capitalize()} starts: walker path")
        return (*voxel_artists, walker_artist)

    output = Path(f"task_2.3_{start_mode}_start.gif")
    writer = PillowWriter(fps=FPS)
    with writer.saving(fig, str(output), dpi=DPI):
        for frame_index in range(len(frames)):
            draw(frame_index)
            writer.grab_frame()
    plt.close(fig)
    print(f"Saved {output}")


def main() -> None:
    for mode in ("random", "sphere"):
        save_animation(mode)


if __name__ == "__main__":
    main()

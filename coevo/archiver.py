"""
输出归档管理 - 按迭代特征+时间戳归档 PPT 和日志
"""

import os
from datetime import datetime


class OutputArchiver:
    """管理输出文件的命名和日志轮转"""

    @staticmethod
    def archive_path(scenario: str, family: str, score: float,
                     converged: bool = False, rounds: int = 0,
                     base_dir: str = None) -> str:
        """
        生成归档路径: outputs/{scenario}/{时间戳}_{family}_s{分数}_{状态}.pptx
        """
        if base_dir is None:
            base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs")

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        status = "pass" if converged else f"r{rounds}"
        filename = f"{ts}_{family}_s{score:.1f}_{status}.pptx"
        path = os.path.join(base_dir, scenario, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        return path

    @staticmethod
    def archive_log(scenario: str, base_dir: str = None) -> str:
        """
        生成日志路径: coevo_logs/{scenario}/{时间戳}_log.json
        不覆盖旧日志。
        """
        if base_dir is None:
            base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "coevo_logs")

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(base_dir, scenario, f"{ts}_log.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        return path

    @staticmethod
    def cleanup_old(scenario: str, keep: int = 10, base_dir: str = None):
        """保留最近 N 个输出文件，删除更早的"""
        if base_dir is None:
            base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "outputs")

        scenario_dir = os.path.join(base_dir, scenario)
        if not os.path.isdir(scenario_dir):
            return

        files = sorted(
            [f for f in os.listdir(scenario_dir) if f.endswith('.pptx')],
            reverse=True,
        )
        for old_file in files[keep:]:
            os.remove(os.path.join(scenario_dir, old_file))

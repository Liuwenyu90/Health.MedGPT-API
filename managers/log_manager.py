from datetime import datetime
import os


class log_manager:
    """日志"""

    def write(type="normal", title=None, content=None):
        """写普通日志"""
        log_dir = os.path.join(os.getcwd(), "static.logs\\" + type)
        os.makedirs(log_dir, exist_ok=True)

        with open(
                f"{log_dir}\\{datetime.now().strftime('%Y-%m-%d')}.log",
                "a",
                encoding="utf-8",
        ) as file:
            file.write(
                f"****************************** { datetime.now()} ******************************\n"
            )

            if title is not None:
                file.write(str(title) + "\n")
            if content is not None:
                file.write(str(content) + "\n")
            file.write("\n")

    def write_error(title=None, content=None):
        """写错误日志"""
        log_manager.write(type="error", title=title, content=content)

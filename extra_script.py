Import("env")
import os


def load_dotenv(path):
    values = {}
    if not os.path.exists(path):
        return values
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


project_dir = env.subst("$PROJECT_DIR")
dotenv_path = os.path.join(project_dir, ".env")
config = load_dotenv(dotenv_path)

webhook_url = config.get("DISCORD_WEBHOOK_URL", "")
enable_webhook = config.get("ENABLE_DISCORD_WEBHOOK", "false").lower() in ("1", "true", "yes", "on")

build_flags = []
if webhook_url:
    build_flags.append('-DDISCORD_WEBHOOK_URL=\\"%s\\"' % webhook_url)

build_flags.append('-DENABLE_DISCORD_WEBHOOK=%d' % (1 if enable_webhook else 0))

env.Append(BUILD_FLAGS=build_flags)

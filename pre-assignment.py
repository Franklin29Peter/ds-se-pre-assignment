from pydriller import Repository
import re

# 🔹 Your inputs
REPO_PATH = "C:/projects/pre-assignment/jclouds"


ISSUE_IDS = [
    "JCLOUDS-27",
    "JCLOUDS-43",
    "JCLOUDS-276",
    "JCLOUDS-435",
    "JCLOUDS-1548"
]

# 🔹 Prepare regex patterns (flexible matching)
patterns = []
for issue in ISSUE_IDS:
    num = issue.split("-")[1]
    patterns.append(re.compile(rf"\bJCLOUDS?[-\s]?{num}\b", re.IGNORECASE))

# 🔹 Storage
unique_commits = {}
total_files_changed = 0
total_dmm_score = 0
valid_dmm_commits = 0

# 🔍 Traverse repo
for commit in Repository(REPO_PATH).traverse_commits():

    message = commit.msg

    # Check if commit matches any issue
    if any(p.search(message) for p in patterns):

        if commit.hash not in unique_commits:
            unique_commits[commit.hash] = commit



# 📊 Process commits
global_files = set()

for commit in unique_commits.values():

    files = set()

    for mod in commit.modified_files:
        if mod.new_path:
            files.add(mod.new_path)
            global_files.add(mod.new_path)
        elif mod.old_path:
            files.add(mod.old_path)
            global_files.add(mod.old_path)

    total_files_changed += len(files)

    # DMM metrics
    if (commit.dmm_unit_size is not None and
        commit.dmm_unit_complexity is not None and
        commit.dmm_unit_interfacing is not None):

        dmm = (
            commit.dmm_unit_size +
            commit.dmm_unit_complexity +
            commit.dmm_unit_interfacing
        ) / 3

        total_dmm_score += dmm
        valid_dmm_commits += 1

# 📈 Final calculations
total_commits = len(unique_commits)

avg_files = total_files_changed / total_commits if total_commits else 0
avg_dmm = total_dmm_score / valid_dmm_commits if valid_dmm_commits else 0

# # 📢 Output
# print("Total unique commits:", total_commits)
# print("Average files changed per commit:", round(avg_files, 2))
# print("Average DMM score:", round(avg_dmm, 4))

total_commits = len(unique_commits)

avg_files = total_files_changed / total_commits if total_commits else 0
avg_dmm = total_dmm_score / valid_dmm_commits if valid_dmm_commits else 0

print("Total commits analyzed:", total_commits)
print("Total unique files changed (global):", len(global_files))
print("Average files changed per commit:", round(avg_files, 2))
print("Average DMM score:", round(avg_dmm, 4))
from utilities import finding_path,generate_srt_string,opening_file_draft,save_to_srt_file


print("Capcut Draft JSON to Srt file")
print("---------------------------------- \n")

print("By default path is set to '/Movies/CapCut/User Data/Projects/com.lveditor.draft'")
capcut_user_path = input("Please input your capcut Draft folder (type ENTER if default path is same) : ")

if capcut_user_path == "" :
    project_path = finding_path()
else :
    project_path = finding_path(capcut_user_path)

content = opening_file_draft(project_path)
str_string = generate_srt_string(content)
save_to_srt_file(str_string)


import json
from pathlib import Path
import re
import pandas as pd
from datetime import timedelta
import uuid
import sys




def finding_path(path="/Movies/CapCut/User Data/Projects/com.lveditor.draft"):

    p = Path(f"{Path.home()}{path}")

    if not p.exists() : 
        print("Error : Invalid path, Please insert correct path")
        sys.exit(1)

    directories = [item for item in p.iterdir() if item.is_dir()]

    for index,item in enumerate(directories):
        print(f"{index+1}. {item.name}")

    try : 
        user_selection = int(input("\nselect your directory project (make sure it has 'draft_info.json') : "))
        if user_selection > index+1 or user_selection <= 0:

            raise Exception(f"please Input number 1 { "" if index <= 1 else "-"} {index + 1}")
    except ValueError as e:
        print(f"please Input number number only")
        sys.exit(1)
    except Exception as e:
        print(e)
        sys.exit(1)

    # def look_json_file()
    selected_folder_path = str(directories[user_selection - 1])
    p2 = Path(selected_folder_path)

    # look up is there draft_info.json
    json_path:list[str] = []
    data = list(p2.iterdir() )

    for index, path in enumerate(data):
        if(path.name == "draft_info.json"):
            json_path.append(str(path))

    if json_path.__len__() == 0 :
        print("Error : 'draft_info.json' not found, please check manually")
    elif json_path.__len__() > 1 :
        print("Error : there are 2 'draft_info.json', please check manually")

    print("Info : file 'draft_info.json' found... ")
    return json_path[0]

def randomId():
    id = uuid.uuid4()
    truncate_id = str(id)[:6]
    return truncate_id

def microsecond_to_srt_time(microsecond):
     ms = round(microsecond / 1000)
     total_second = ms // 1000
     milisecond = ms % 1000

     td = str(timedelta(seconds=total_second))
     result =  f"{td},{milisecond:03d}"
     return result

def convert_to_srt(sub_data:dict, index:int):
     start_us = sub_data["start"]
     duration_us = sub_data["duration"]

     end_us = start_us + duration_us
     start_time_srt = microsecond_to_srt_time(start_us)
     end_time_srt = microsecond_to_srt_time(end_us)
     content = sub_data["content"]

     str_block = (
          f"{index}\n"
          f"{start_time_srt} --> {end_time_srt}\n"
          f"{content}\n"
          "\n"
     )


     return str_block
    
def subractText(pattern, text):
    match = re.search(pattern,text)
    if match :
        result = match.group(1)
        return result
    else :
        print("No text found inside square brackets.")

def prettyJson(Json):
        print(json.dumps(Json,indent=4,ensure_ascii=False))


def opening_file_draft(file_path:str):
     try:
        with open(file_path,"r",encoding='utf-8') as file:
            content = json.load(file)
    
     except json.JSONDecodeError : 
         print("Error: The file content is not valid JSON.")
     except FileNotFoundError : 
        print(f"File path {file_path} Not found")
     except Exception as e:
        print(f"Error occurred : {e}")
     print("Info : file 'draft_info.json' opened...")
     return content

def generate_srt_string(content):
        chinese_text_list =content["materials"]["texts"]
        duration_text_list = content["tracks"][1]["segments"]

        chinese_char_only = [
                {"id" : item["id"], "content" : subractText(r"\[(.+?)\]",item["content"])}
                for item in chinese_text_list
            ]
        duration_only = [
            {"material_id" : item["material_id"], "duration": item["target_timerange"] }
            for item in duration_text_list
        ]
    
        # pandas Area
        df_char = pd.DataFrame(chinese_char_only)
        df_dur = pd.DataFrame(duration_only)

        df_nested = df_dur["duration"].apply(pd.Series)
        df_dur = df_dur.drop(columns=["duration"])
        df_dur = pd.merge(df_dur, df_nested,left_index=True, right_index=True, how='left')
        
        merged_df = pd.merge( df_char, df_dur, left_on='id', right_on='material_id',how='left')
        merged_df = merged_df.drop(columns=["material_id"])
        joined_list = merged_df.to_dict('records')


        srt_content_list = []
        for index,item in enumerate(joined_list) :
            srt_content_list.append(convert_to_srt(item,index + 1)) 

        srt_content_string = "\n".join(srt_content_list)
        
        print("Info : Converted into SRT...")
        return srt_content_string


def save_to_srt_file(srt_content_string):
    # write to new file .srt
    print("\nBy default .srt file will save on current directory, type ENTER if yes")
    user_input = input("Input srt file  : ") 
    if user_input == "":
        path = f"./sub{randomId()}.srt" 
    else:
        path = f"./{user_input}.srt" 
    try:
        with open(path,"w") as file:
            file.write(srt_content_string)
            print("Info :file successfully created...")

    except IOError as e :
        print(f"file error occurred while writing : {e}")

# CatoEE.py
#
# This script is supplied as a demonstration of how to access the Cato API with Python. It
# is not an official Cato release and is provided with no guarantees of support. Error handling
# is restricted to the bare minimum required for the script to work with the API, and may not be
# sufficient for production environments.



import csv
import datetime
import json
import os
import ssl
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from optparse import OptionParser

import tkinter as tk
from tkinter import ttk

# Try to import python-dotenv for .env file support
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False


########################################################################################
########################################################################################
########################################################################################
# Helper functions and globals

# log debug output
def log(text):
    if options.verbose or options.veryverbose:
        print(f"LOG {datetime.datetime.utcnow()}> {text}")

# log detailed debug output
def logd(text):
    if options.veryverbose:
        log(text)



#
# entityLookup
#
# An implementation of entityLookup so we can map entity names to IDs.
# Returns a list of entityInfo objects we can iterate over.
#
def entityLookup(entity_type, search_text=""):

    # the list of entityinfos
    entityinfos = []

    # API call loop
    iteration = 1
    total_count = 0
    variables = {
        "accountID": options.ID,
        "type": entity_type,
        "search": search_text
    }
    while True:

        #
        # send the current iteration's query
        #
        query = '''
query entityLookup($accountID:ID!, $type:EntityType!, $from:Int, $search:String) {
    entityLookup(accountID:$accountID type:$type from:$from search:$search limit:1000 sort:[{field:"name",order:asc}]) {
		total
		items {
			entity {
				id
				name
				type
      		}
  			description
  			helperFields
    	}
    }
}
'''
        variables["from"] = total_count
        success,resp = send("entityLookup",variables,query)
        if not success:
            log(resp)
            return entityinfos

        #
        # Debug printing
        #
        count = len(resp["data"]["entityLookup"]["items"])
        total_count += count
        total = int(resp["data"]["entityLookup"]["total"])
        line = f"iteration:{iteration} count:{count} total_count:{total_count} Total:{total}"
        if len(resp["data"]["entityLookup"]["items"]) > 0:
            if resp["data"]["entityLookup"]["items"][0]["entity"]["name"] is not None:
                line += " " + resp["data"]["entityLookup"]["items"][0]["entity"]["name"]
            if resp["data"]["entityLookup"]["items"][-1]["entity"]["name"] is not None:
                line += " - " + resp["data"]["entityLookup"]["items"][-1]["entity"]["name"]
        logd(line)

        #
        # add to the list of entityinfos
        #
        entityinfos += resp["data"]["entityLookup"]["items"]

        #
        # Check if we're finished and can exit the loop
        #
        iteration += 1
        if total_count >= total:
            break

    # return our entityinfos
    return entityinfos



def IntrospectionQuery():
    operation = "IntrospectionQuery"
    variables = {}
    query = '''
query IntrospectionQuery {
  __schema {
    description
  }
}
'''        
    # send query
    success,resp = send(operation,variables,query)
    if not success:
        log(f'Introspection query failure: {resp}')
        return success, resp
    return success, resp["data"]



#
# send GQL query string to API, return JSON
# if we hit a network error, retry ten times with a 2 second sleep
#
def send(operation,variables,query):
    global api_call_count
    retry_count = 0
    params = {
        "operationName": operation,
        "variables": variables,
        "query": query
    }
    data=json.dumps(params).encode("ascii")
    headers = { 'x-api-key': options.api_key,'Content-Type':'application/json'}
    
    # Create SSL context with proper certificate verification
    ssl_context = ssl.create_default_context()
    
    while True:
        if retry_count > 10:
            print("FATAL ERROR retry count exceeded")
            sys.exit(1)
        try:
            request = urllib.request.Request(url='https://api.catonetworks.com/api/v1/graphql2',
                data=data,headers=headers)
            response = urllib.request.urlopen(request, context=ssl_context, timeout=30)
            api_call_count += 1
        except Exception as e:
            if str(e).find("HTTP Error 422: Unprocessable Entity") != -1:
                print(f"FATAL ERROR {e}")
                sys.exit(1)
            log(f"ERROR {retry_count}: {e}, sleeping 2 seconds then retrying")
            time.sleep(2)
            retry_count += 1
            continue
        result_data = response.read()
        if result_data[:48] == b'{"errors":[{"message":"rate limit for operation:':
            log("RATE LIMIT sleeping 5 seconds then retrying")
            time.sleep(5)
            continue
        break
    result = json.loads(result_data.decode('utf-8','replace'))
    logd(result)
    if "errors" in result:
        log(f"API error: {result_data}")
        return False,result
    return True,result



########################################################################################
########################################################################################
########################################################################################
# start of the main program


api_call_count = 0
start = datetime.datetime.now()


#
# Load environment variables from .env file if available
#
if DOTENV_AVAILABLE:
    load_dotenv()

#
# Process options
#
parser = OptionParser()
parser.add_option("-v", dest="verbose", action="store_true", help="Print debug info")
parser.add_option("-V", dest="veryverbose", action="store_true", help="Print detailed debug info")
parser.add_option("-b", action="store_true", dest="widget_borders", help="Display widget borders")
(options, args) = parser.parse_args()

# Get credentials from environment variables
options.api_key = os.getenv('CATO_API_KEY')
options.ID = os.getenv('CATO_ACCOUNT_ID')

# Check if we have the required credentials
if options.api_key is None or options.ID is None:
    print("ERROR: Missing required credentials")
    print("")
    print("Please provide credentials via:")
    print("1. Environment variables: CATO_API_KEY and CATO_ACCOUNT_ID")
    print("2. .env file with CATO_API_KEY and CATO_ACCOUNT_ID")
    print("")
    if not DOTENV_AVAILABLE:
        print("NOTE: Install python-dotenv for .env file support: pip install python-dotenv")
        print("      Or set environment variables directly without .env file")
    print("")
    print("Example setup:")
    print("  cp .env.example .env")
    print("  # Edit .env with your credentials")
    print("  python CatoEE.py")
    print("")
    print("Or with environment variables:")
    print("  export CATO_API_KEY='your_api_key'")
    print("  export CATO_ACCOUNT_ID='your_account_id'")
    print("  python CatoEE.py")
    print("")
    sys.exit(1)
if options.widget_borders:
  print("[*] Widget borders enabled")
  border_relief="solid"
  border_frame=3
  border_widget=1
else:
  border_relief="flat"
  border_frame=0
  border_widget=0



#
# Get the schema from IntrospectionQuery
#
print(f'[*] Fetching the schema')
success, schema = IntrospectionQuery()
if not success:
    print(f"Unable to get schema: {schema}")
    sys.exit(1)
logd(f'Schema:\n{json.dumps(schema, indent=2)}')



#
# Parse the schema for the enums
#
#
print('[*] Collecting enums')
enums = {}
for obj in sorted(schema["__schema"]["types"], key=lambda X: X["name"]):
    log(f'Checking {obj["kind"]}:{obj["name"]}')
    if obj["kind"] == "ENUM":
        logd(f'{obj["name"]}:\n{json.dumps(obj, indent=2)}')
        enums[obj["name"]] = sorted([V["name"] for V in obj["enumValues"]])



#
# Iterate over the entityTypes, calling entityLookup for each one
#
print('[*] Loading entities')
entities = {}
for entityType in enums["EntityType"]:
    entities[entityType] = []
    print(f'[*] Fetching {entityType} entities')
    eis = entityLookup(entityType)
    for ei in eis:
        entities[entityType].append(ei)
    log(f'{entityType}: {len(eis)} entities')



#
# Create main window and layout frames
#
print('[*] Creating the main window and layout frames')
root = tk.Tk()
root.title(f'Account {options.ID} Enums and Entities')
frame_middle = tk.Frame(root,borderwidth=border_frame, relief=border_relief)
frame_middle.grid(row=0, column=0, sticky="nsew")
frame_bottom = tk.Frame(root,borderwidth=border_frame, relief=border_relief)
frame_bottom.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
root.rowconfigure([0], weight=1)
root.columnconfigure([0], weight=1)


#
# Middle Frame - two LabelFrame
#
lframe_enums = ttk.LabelFrame(frame_middle, text="Enums", borderwidth=border_frame, relief=border_relief)
lframe_enums.grid(row=0, column=0, padx=10, sticky="nsew")
lframe_entities = ttk.LabelFrame(frame_middle, text="Entities", borderwidth=border_frame, relief=border_relief)
lframe_entities.grid(row=0, column=1, sticky="nsew", padx=10)
frame_middle.columnconfigure([1], weight=1, minsize=100)
frame_middle.rowconfigure([0], weight=1)
lframe_enums.rowconfigure([0], weight=1)
lframe_entities.rowconfigure([1], weight=1)
lframe_entities.columnconfigure([0,1], weight=1)


#
# Middle Frame - Enums listbox
#
list_enums_var = tk.StringVar(value=sorted(enums.keys()))
list_enums = tk.Listbox(lframe_enums, listvariable=list_enums_var, selectmode="SINGLE", exportselection=False, borderwidth=border_widget, relief=border_relief)
list_enums.configure(width=0, height=0)
list_enums.grid(row=0, column=0, padx=5, sticky="nsew")

list_enums.bind("<<ListboxSelect>>", lambda X: draw_enum_detail(list_enums.curselection()[0]))


#
# Middle Frame - Enums detail
#
detail_enums_var = tk.StringVar()
detail_enums = tk.Listbox(lframe_enums, listvariable=detail_enums_var, selectmode="SINGLE", exportselection=False, borderwidth=border_widget, relief=border_relief)
detail_enums.grid(row=0, column=1, sticky="nsew")
lframe_enums.columnconfigure([1], weight=1)

def draw_enum_detail(index):
    name = sorted(enums.keys())[index]
    detail_enums_var.set(sorted(enums[name]))


#
# Middle Frame - Entities listbox
#
list_entities_var = tk.StringVar(value=enums["EntityType"])
list_entities = tk.Listbox(lframe_entities, listvariable=list_entities_var, borderwidth=border_widget, relief=border_relief)
list_entities.configure(width=0, height=0)
list_entities.grid(row=0, column=0, sticky="ew", padx=5)

list_entities.bind("<<ListboxSelect>>", lambda X: draw_entities_tree(list_entities.curselection()))


#
# Middle Frame - Entities Tree
#
detail_entities = ttk.Treeview(lframe_entities, selectmode="browse")
detail_entities.grid(row=0, column=1, sticky="nsew")

# Add additional columns
detail_entities["columns"] = ("Name", "Description", "HelperFields")

# Define column widths
detail_entities.column("#0", width=60)
detail_entities.column("Name", width=400)
detail_entities.column("Description", width=200)
detail_entities.column("HelperFields", width=200)

# Define column headers
detail_entities.heading("#0", text="ID")
detail_entities.heading("Name", text="Name")
detail_entities.heading("Description", text="Description")
detail_entities.heading("HelperFields", text="Helper Fields")

def draw_entities_tree(selindex):
    if len(selindex) > 0:
        index = selindex[0]
        detail_entities.delete(*detail_entities.get_children())
        name = enums["EntityType"][index]
        for ei in entities[name]:
            detail_entities.insert(
                '',                             # parent ID, blank == root
                "end",                          # position to insert
                f'{name}:{ei["entity"]["id"]}', # ID to use in treeview
                text=ei["entity"]["id"],        # display text for first column
                values=(ei["entity"]["name"],   # other columns
                    ei["description"],
                    f'{ei["helperFields"]}')
            )

detail_entities.bind("<<TreeviewSelect>>", lambda X: draw_entity(detail_entities.selection()))


#
# Middle Frame - Entities label
#
text_entity = tk.Text(lframe_entities, borderwidth=border_widget, relief=border_relief)
text_entity.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=5)

def draw_entity(index):
    if len(index) > 0:
        item_id = index[0]
        text_entity.delete("0.0", "end")
        entity_text = f'ERROR {item_id} not found'
        entity_type, entity_id = item_id.split(":")
        for ei in entities[entity_type]:
            if ei["entity"]["id"] == entity_id:
                entity_text = f'{json.dumps(ei, indent=2)}'
        text_entity.insert("0.0", entity_text)


#
# Middle Frame - Search
#
frame_search = tk.Frame(lframe_entities,borderwidth=border_frame, relief=border_relief)
frame_search.grid(row=2, column=0, columnspan=2, pady=5, sticky="ew")
search_label = tk.Label(frame_search, text="Search text:", borderwidth=border_widget, relief=border_relief)
search_label.grid(row=0, column=0)
search_entry = tk.Entry(frame_search, borderwidth=border_widget, relief=border_relief)
search_entry.grid(row=0, column=1, sticky="ew")
button_search = ttk.Button(frame_search, text="Search")
button_search.grid(row=0, column=2, sticky="w")
frame_search.columnconfigure([1], weight=1)

def on_search():
    search_text = search_entry.get()
    search_entities = []
    for entity_type in sorted(entities.keys()):
        for ei in entities[entity_type]:
            if search_text.lower() in json.dumps(ei).lower():
                search_entities.append(ei)

    detail_entities.delete(*detail_entities.get_children())
    for ei in search_entities:
        detail_entities.insert(
            '',                             # parent ID, blank == root
            "end",                          # position to insert
            f'{ei["entity"]["type"]}:{ei["entity"]["id"]}', # ID to use in treeview
            text=ei["entity"]["id"],        # display text for first column
            values=(ei["entity"]["name"],   # other columns
                ei["description"],
                f'{ei["helperFields"]}')
        )
button_search.configure(command=on_search)


#
# Bottom Frame
#
button_exit = ttk.Button(frame_bottom, text="Exit", command=lambda: root.destroy())
button_exit.grid(row=0, column=0, sticky="e")
frame_bottom.columnconfigure([0], weight=1)


#
# Launch the GUI
#
root.mainloop()




end = datetime.datetime.now()
log(f"OK {api_call_count} API calls in {end-start}")

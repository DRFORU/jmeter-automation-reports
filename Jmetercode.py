import subprocess
from datetime import datetime
from lxml import etree
import os
import json

def print_structure(jmx_file_path):
    try:
        tree = etree.parse(jmx_file_path)
        root = tree.getroot()
        print(f"Root tag: {root.tag}")
        print(f"Root attributes: {root.attrib}")
        print("\nFirst few elements in the JMX file:")
        for elem in list(root.iter())[:10]:
            print(f"Tag: {elem.tag}, Attributes: {elem.attrib}")
    except Exception as e:
        print(f"An error occurred while printing structure: {e}")

def enable_thread_groups(jmx_file_path, thread_group_names, enable=True):
    try:
        tree = etree.parse(jmx_file_path)
        root = tree.getroot()
        for thread_group_name in thread_group_names:
            elements = root.xpath(f"//ThreadGroup[@testname='{thread_group_name}']")
            print(f"Found {len(elements)} elements for ThreadGroup '{thread_group_name}'")
            for element in elements:
                if enable:
                    if element.get('enabled') == 'false':
                        element.attrib.pop('enabled')
                        print(f"Enabled ThreadGroup: {thread_group_name}")
                    else:
                        print(f"ThreadGroup {thread_group_name} is already enabled.")
                else:
                    element.set('enabled', 'false')
                    print(f"Disabled ThreadGroup: {thread_group_name}")
        tree.write(jmx_file_path, pretty_print=True, xml_declaration=True, encoding="UTF-8")
        print(f"JMX file '{jmx_file_path}' updated successfully.")
    except Exception as e:
        print(f"An error occurred while enabling/disabling thread groups: {e}")

def set_thread_group_threads(jmx_file_path, thread_group_name, num_threads):
    try:
        tree = etree.parse(jmx_file_path)
        root = tree.getroot()
        thread_groups = root.xpath(f"//ThreadGroup[@testname='{thread_group_name}']")
        print(f"Found {len(thread_groups)} elements for ThreadGroup '{thread_group_name}'")
        for tg in thread_groups:
            num_threads_elements = tg.xpath(".//intProp[@name='ThreadGroup.num_threads']")
            for num_threads_element in num_threads_elements:
                old_value = num_threads_element.text
                num_threads_element.text = str(num_threads)
                print(f"Changed ThreadGroup.num_threads from {old_value} to {num_threads} for {thread_group_name}")
        tree.write(jmx_file_path, pretty_print=True, xml_declaration=True, encoding="UTF-8")
        print(f"JMX file '{jmx_file_path}' updated successfully.")
    except Exception as e:
        print(f"An error occurred while setting thread group threads: {e}")

def set_http_request_enabled(jmx_file_path, http_request_name, enable=True):
    try:
        # Parse the JMX file
        tree = etree.parse(jmx_file_path)
        root = tree.getroot()

        # Find all HTTP Samplers with the specified test name
        http_requests = root.xpath(f"//HTTPSamplerProxy[@testname='{http_request_name}']")
        print(f"Found {len(http_requests)} HTTP request(s) with test name '{http_request_name}'")

        for http_request in http_requests:
            if enable:
                # If the 'enabled' attribute is 'false', remove it to enable the request
                if http_request.get('enabled') == 'false':
                    http_request.attrib.pop('enabled')
                    print(f"Enabled HTTP request: {http_request_name}")
                else:
                    print(f"HTTP request {http_request_name} is already enabled.")
            else:
                # Set the 'enabled' attribute to 'false' to disable the request
                http_request.set('enabled', 'false')
                print(f"Disabled HTTP request: {http_request_name}")

        # Write the updated tree back to the JMX file
        tree.write(jmx_file_path, pretty_print=True, xml_declaration=True, encoding="UTF-8")
        print(f"JMX file '{jmx_file_path}' updated successfully.")
    except Exception as e:
        print(f"An error occurred while enabling/disabling HTTP requests: {e}")

def set_access_tokens(jmx_file_path, apikey, token):
    try:
        tree = etree.parse(jmx_file_path)
        root = tree.getroot()
        
        # Assuming tokens are in User Defined Variables named 'ApiKey and invalid id'
        udvs = root.xpath("//Arguments[@testname='ApiKey and invalid id']")
        print(f"Found {len(udvs)} User Defined Variables elements with name 'ApiKey and invalid id'")
        
        if udvs:
            udv_collection = udvs[0].find("collectionProp")
            
            apikey_set = False
            token_set = False
            
            for element in udv_collection.iter("elementProp"):
                name_elem = element.find("stringProp[@name='Argument.name']")
                value_elem = element.find("stringProp[@name='Argument.value']")
                
                if name_elem is not None and value_elem is not None:
                    if name_elem.text == "apikey":
                        value_elem.text = apikey
                        apikey_set = True
                        print("Set apikey in User Defined Variables 'ApiKey and invalid id'")
                    elif name_elem.text == "token":
                        value_elem.text = token
                        token_set = True
                        print("Set token in User Defined Variables 'ApiKey and invalid id'")
            
            # If the tokens were not found, create new elements
            if not apikey_set:
                new_apikey = etree.SubElement(udv_collection, "elementProp", name="apikey", elementType="Argument")
                name_apikey = etree.SubElement(new_apikey, "stringProp", name="Argument.name")
                name_apikey.text = "apikey"
                value_apikey = etree.SubElement(new_apikey, "stringProp", name="Argument.value")
                value_apikey.text = apikey
                print("Added apikey to User Defined Variables 'ApiKey and invalid id'")
            
            if not token_set:
                new_token = etree.SubElement(udv_collection, "elementProp", name="token", elementType="Argument")
                name_token = etree.SubElement(new_token, "stringProp", name="Argument.name")
                name_token.text = "token"
                value_token = etree.SubElement(new_token, "stringProp", name="Argument.value")
                value_token.text = token
                print("Added token to User Defined Variables 'ApiKey and invalid id'")
        
        tree.write(jmx_file_path, pretty_print=True, xml_declaration=True, encoding="UTF-8")
        print(f"JMX file '{jmx_file_path}' updated successfully with access tokens.")
    except Exception as e:
        print(f"An error occurred while setting access tokens: {e}")

def run_jmeter(jmx_file, results_file, report_dir):
    jmeter_command = [
        r"C:\Users\Durgarao\Downloads\Jmeter\apache-jmeter-5.6.3\bin\jmeter.bat",
        "-n",
        "-t", jmx_file,
        "-l", results_file,
        "-e",
        "-o", report_dir
    ]
    try:
        subprocess.run(jmeter_command, check=True)
        print("JMeter script executed successfully.")
    except subprocess.CalledProcessError as e:
        print("An error occurred while executing the JMeter script:")
        print(e)

if __name__ == "__main__":
    # Manually set the project directory
    project_dir = r"C:\Users\Durgarao\Downloads"

    jmx_file = os.path.join(project_dir, "API Testing", "Dotsupply.jmx")
    thread_group_names = ['Dotsupply_APIs']
    num_threads = 10

    print_structure(jmx_file)
    
    enable_thread_groups(jmx_file, ['Dotsupply_APIs'], enable=True)
   # enable_thread_groups(jmx_file, ['Ideazmeet_APIs'], enable=False)

    http_request_name = "Login_DotSupply"
    set_http_request_enabled(jmx_file, http_request_name, enable=True)  # To enable the request
    
    for thread_group_name in thread_group_names:
        set_thread_group_threads(jmx_file, thread_group_name, num_threads)

    # path to Authorization.json file
    
    #config_path = os.path.join(project_dir, "Jmeter Config Test", "Global_Jsons", "Authorization.json")
    #with open(config_path, 'r') as config_file:
        #config = json.load(config_file)
        #apikey = config.get("apikey")
        #token = config.get("token")

    #set_access_tokens(jmx_file, apikey, token)
    
    current_datetime = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    
    results_file = os.path.join(project_dir, "API Testing", "Reports", f"results_{current_datetime}.jtl")
    report_dir = os.path.join(project_dir, "API Testing", "Reports", f"report_{current_datetime}")
    
    os.makedirs(os.path.dirname(results_file), exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)
    
    run_jmeter(jmx_file, results_file, report_dir)

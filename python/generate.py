#!/usr/bin/python

import inspect
import json
import logging
import os
import pathlib
import sys
import types
import re

import docstring_parser
import directives.stoutput as stoutput
import directives.stcode as stcode
import streamlit
import streamlit.components.v1 as componentsv1
import streamlit.components.v2 as componentsv2
import streamlit.testing.v1.element_tree as element_tree
import utils
from docutils.core import publish_parts
from docutils.parsers.rst import directives
from html import escape
from numpydoc.docscrape import NumpyDocString
from streamlit.components.v2.bidi_component import BidiComponentResult
from streamlit.components.v2.types import ComponentRenderer
from streamlit.elements.lib.mutable_status_container import StatusContainer
from streamlit.elements.lib.card_container import CardContainer
from streamlit.elements.lib.grid_container import GridContainer
from streamlit.testing.v1.app_test import AppTest
from streamlit.runtime.caching.cache_utils import CachedFunc
from streamlit.elements.plotly_chart import PlotlyState, PlotlySelectionState
from streamlit.elements.vega_charts import VegaLiteState
from streamlit.elements.echarts_chart import EChartsState, EChartsSelectionState
from streamlit.elements.arrow import DataframeState, DataframeSelectionState
from streamlit.elements.deck_gl_json_chart import PydeckState, PydeckSelectionState
from streamlit.elements.widgets.data_editor import DataEditorState
from streamlit.elements.lib.column_config_utils import ButtonColumnClickState
from streamlit.elements.widgets.chat import ChatInputValue
from streamlit.runtime.uploaded_file_manager import UploadedFile
from streamlit.elements.lib.mutable_expander_container import ExpanderContainer
from streamlit.elements.lib.mutable_popover_container import PopoverContainer
from streamlit.elements.lib.mutable_tab_container import TabContainer
from streamlit.navigation import page
from streamlit.navigation.page import StreamlitPage
from typing import Protocol

VERSION = streamlit.__version__
DEBUG = False

# Set up logging to print debug messages to stdout
logging.basicConfig(stream=sys.stdout, level=logging.DEBUG)


def parse_rst(rst_string):
    """Parses RST string to HTML using docutils."""
    docutil_settings = {"embed_stylesheet": 0}
    # Register custom RST directives
    directives.register_directive("output", stoutput.StOutput)
    directives.register_directive("code-block", stcode.StCode)
    # Convert RST string to HTML using docutils
    document = publish_parts(
        rst_string, writer_name="html", settings_overrides=docutil_settings
    )
    return str(document["body"])


def strip_code_prompts(rst_string):
    """Removes >>> and ... prompts from code blocks in examples."""
    return (
        rst_string.replace("&gt;&gt;&gt; ", "")
        .replace("&gt;&gt;&gt;\n", "\n")
        .replace("\n... ", "\n")
        .replace("\n...", "\n")
    )


def get_github_source(func):
    """Returns a link to the source code on GitHub for a given command."""
    repo_prefix = f"https://github.com/streamlit/streamlit/blob/{VERSION}/lib/"

    if isinstance(func, property) and func.fget is not None:
        # For properties wrapped by a decorator (e.g. @property with
        # @gather_metrics), link to the original getter instead of the wrapper.
        func = func.fget

    if hasattr(func, "__dict__"):
        # For Streamlit commands (e.g. st.spinner) wrapped by decorator
        while "__wrapped__" in func.__dict__:
            # Continue to unwrap until we get to the original function
            func = func.__wrapped__

    # Tuple with three elements: part before the first occurrence of "/streamlit",
    # the string "/streamlit", and the part after "/streamlit"
    # path_parts = func.__code__.co_filename.partition("/streamlit")
    # # Get the line number where the function is defined in the source code
    # line = func.__code__.co_firstlineno

    # return "".join([repo_prefix, path_parts[1], path_parts[2], f"#L{line}"])
    try:
        source_file = inspect.getsourcefile(func)
    except TypeError:
        try:
            # TODO: The inspect module returns the correct line number but not
            # the correct source file for functions with both @property and
            # @gather_metrics. Replace ContextProxy properties with their
            # parent class for the purposes of getting the correct source file.
            # Generalize this two deal with arbitrarily wrapped functions.
            context_obj = getattr(streamlit.runtime.context, "ContextProxy")
            if func.fget.__module__ == context_obj.__module__:
                source_file = inspect.getsourcefile(context_obj)
            else:
                source_file = inspect.getsourcefile(func.fget)
        except AttributeError:
            source_file = inspect.getsourcefile(func.__call__)

    # Get the relative path after the "streamlit" directory
    rel_path = os.path.relpath(
        source_file, start=os.path.join(streamlit.__path__[0], "..")
    )

    # Exit if not in the Streamlit library
    if ".." in rel_path:
        return ""

    try:
        line = inspect.getsourcelines(func)[1]
    except TypeError:
        try:
            line = inspect.getsourcelines(func.fget)[1]
        except AttributeError:
            try:
                line = inspect.getsourcelines(func.__call__)[1]
            except:
                print(f"No line found for {func}")
                return ""
    return "".join([repo_prefix, rel_path, f"#L{line}"])


def get_property_docstring_dict(
    prop, propname, signature_prefix, is_class_method, is_property
):
    """Returns a dictionary containing the docstring information for a given property."""
    docstring_dict = get_docstring_dict(
        prop,
        propname,
        signature_prefix,
        is_class=False,
        is_class_method=is_class_method,
        is_property=is_property,
    )
    if "description" in docstring_dict:
        docstring_dict["description"] = docstring_dict["description"].split("\n")[0]
    else:
        docstring_dict["description"] = ""

    return docstring_dict

def get_attribute_dict_dict(obj, objname, signature_prefix=None):
    # Initialize an empty dictionary to store the object description
    description = {}
    # Get the object's docstring or an empty string if it doesn't have one
    docstring = getattr(obj, "__doc__", "")
    # Set the object's name
    description["name"] = objname
    if DEBUG > 0:
        print(f"DEBUG: get_attribute_dict_dict of {objname}")
    if signature_prefix is None:
        description["signature"] = f"{objname}"
    else:
        description["signature"] = f"{signature_prefix}.{objname}"
    description["is_class"] = True
    description["methods"] = []
    description["source"] = get_github_source(obj)
    parse_docstring(obj, docstring, description, True, False, False)
    return description

def parse_docstring(obj, docstring, description, is_class, is_class_method, is_property):
    try:
        # Explicitly create the 'Example' section which Streamlit seems to use a lot of.
        NumpyDocString.sections.update({"Example": []})
        numpydoc_obj = NumpyDocString(docstring)

        if "Notes" in numpydoc_obj and len(numpydoc_obj["Notes"]) > 0:
            collapsed = "\n".join(numpydoc_obj["Notes"])
            description["notes"] = parse_rst(collapsed)

        if "Warning" in numpydoc_obj and len(numpydoc_obj["Warning"]) > 0:
            collapsed = "\n".join(numpydoc_obj["Warning"])
            description["warnings"] = parse_rst(collapsed)

        if "Example" in numpydoc_obj and len(numpydoc_obj["Example"]) > 0:
            collapsed = "\n".join(numpydoc_obj["Example"])
            description["example"] = strip_code_prompts(parse_rst(collapsed))

        if "Examples" in numpydoc_obj and len(numpydoc_obj["Examples"]) > 0:
            collapsed = "\n".join(numpydoc_obj["Examples"])
            description["examples"] = strip_code_prompts(parse_rst(collapsed))

    except:
        print(f"Failed to parse notes, warning, and/or examples for {obj}.")

    # Parse the docstring using docstring_parser
    docstring_obj = docstring_parser.parse(docstring)

    # Get the short and long descriptions from the docstring object
    short_description = docstring_obj.short_description
    long_description = str(
        ""
        if docstring_obj.long_description is None
        else docstring_obj.long_description
    )

    # Insert a blank line between the short and long description, if the latter exists.
    if long_description:
        description["description"] = parse_rst(
            "\n\n".join([short_description, long_description])
        )
    else:
        description["description"] = short_description

    if is_property and is_class_method:
        description["description"] = parse_rst(short_description)
    else:
        description["description"] = parse_rst(
            "\n\n".join([short_description, long_description])
        )

    # Initialize the list of arguments in the description dictionary
    description["args"] = []
    # Iterate through the parameters from the parsed docstring
    for param in docstring_obj.params:
        arg_obj = {}  # Create an argument object dictionary
        arg_obj["name"] = escape(param.arg_name)  # Store the argument name
        arg_obj["type_name"] = param.type_name  # Store the argument type
        arg_obj["is_optional"] = param.is_optional  # Store the optional flag
        if (not is_class) and callable(obj):
            if param.arg_name.startswith("**"):
                arg_obj["is_kwarg_only"] = True
            elif param.arg_name == "*args":
                arg_obj["is_kwarg_only"] = False
            else:
                try:
                    # Check if the function is a bound method
                    if isinstance(obj, types.MethodType):
                        # Get the signature of the function object being bound
                        sig = inspect.signature(obj.__func__)
                    else:
                        # Get the signature of the function
                        sig = inspect.signature(obj)
                    param_obj = sig.parameters[param.arg_name]
                    arg_obj["is_kwarg_only"] = (param_obj.kind is param_obj.KEYWORD_ONLY)
                except:
                    print(sig)
                    print(f"Can't find {param.arg_name} as an argument for {obj}")
        # Check for inline deprecation directives within the parameter description
        # and extract them before parsing the main description
        param_description = param.description or ""
        deprecation_text = None
        
        if param_description and ".. deprecated::" in param_description:
            # Extract the deprecation message from the parameter description
            deprecation_match = re.search(r'\.\.[ ]*deprecated::[ ]*\n(.*?)(?=\n\n|\n[^ ]|\Z)', param_description, re.DOTALL | re.IGNORECASE)
            if deprecation_match:
                deprecation_text = deprecation_match.group(1).strip()
                # Remove leading whitespace from each line to clean up the text
                deprecation_lines = [line.strip() for line in deprecation_text.split('\n')]
                deprecation_text = '\n'.join(line for line in deprecation_lines if line)
                
                # Remove the entire deprecation directive from the parameter description
                param_description = re.sub(r'\.\.[ ]*deprecated::.*?(?=\n\n|\n[^ ]|\Z)', '', param_description, flags=re.DOTALL | re.IGNORECASE).strip()
                
                arg_obj["deprecated"] = {
                    "deprecated": True,
                    "deprecatedText": parse_rst(deprecation_text),
                }

        arg_obj["description"] = (
            parse_rst(param_description) if param_description else ""
        )  # Store the argument description (parsed from RST to HTML, with deprecation directive removed)
        arg_obj["default"] = param.default  # Store the default value

        # Check if the argument is deprecated (original global deprecation check - commented out)
        # if docstring_obj.deprecation:
        #     match = re.search("``[^ `]*``", docstring_obj.deprecation.description)
        #     if match is not None and match.group(0) == f"``{param.arg_name}``":
        #         # Add the deprecated flag and the deprecation message to the argument object
        #         arg_obj["deprecated"] = {
        #             "deprecated": True,
        #             "deprecatedText": parse_rst(docstring_obj.deprecation.description),
        #         }
        
        # Append the argument object to the list of arguments
        description["args"].append(arg_obj)

    description["returns"] = []
    if type(docstring_obj.returns) is not None:
        for returns in docstring_obj.many_returns:
            return_obj = {}
            return_obj["type_name"] = returns.type_name
            return_obj["is_generator"] = returns.is_generator
            return_obj["description"] = (
                parse_rst(returns.description) if returns.description else ""
            )
            return_obj["return_name"] = returns.return_name
            description["returns"].append(return_obj)

    description["source"] = get_github_source(obj)
    return # Description dictionary is mutated

def get_docstring_dict(
    obj, objname, signature_prefix, is_class, is_class_method, is_property
):
    """Returns a dictionary containing the docstring information for a given object (function or class)."""
    # Initialize an empty dictionary to store the object description
    description = {}
    # Get the object's docstring or an empty string if it doesn't have one
    docstring = getattr(obj, "__doc__", "")
    # A method that overrides a documented parent method without its own
    # docstring (for example, to add a check before calling super()) uses the
    # parent's docstring, as it would if the method were inherited.
    if not docstring and is_class_method:
        docstring = inspect.getdoc(obj) or ""
    # Set the object's name
    description["name"] = objname
    # If the object is a class, store its methods and their signatures
    if is_class:
        # Get the class's signature without annotations
        arguments = get_sig_string_without_annots(obj)
        if arguments is None:
            arguments = ""
        # Strip "." in case key_prefix==""
        description["signature"] = f"{signature_prefix}.{objname}({arguments})".strip(".")
        description["is_class"] = True
        # Get the class's methods
        methods = inspect.getmembers(obj, inspect.isfunction)
        # Check if methods is empty
        if not methods:
            # assign the objects functions to methods
            methods = inspect.getmembers(obj, inspect.ismethod)
        # Initialize an empty dictionary to store the methods and their signatures
        description["methods"] = []
        # Iterate through the class's methods
        for method_name, method in methods:
            # Skip methods that start with an underscore
            if method_name.startswith("_"):
                continue
            meth_obj = {}
            meth_obj = get_function_docstring_dict(
                method,
                method_name,
                f"{signature_prefix}.{method_name}",
                is_class_method=True,
            )
            if meth_obj["source"] == "":
                continue
            description["methods"].append(meth_obj)

        # Get the class's properties
        properties = [
            (name, prop)
            for name, prop in inspect.getmembers(obj, lambda x: isinstance(x, property))
        ]
        # Initialize an empty dictionary to store the properties and their signatures
        description["properties"] = []
        # Iterate through the class's properties
        for prop_name, prop in properties:
            # Skip properties that start with an underscore
            if prop_name.startswith("_"):
                continue
            prop_obj = {}
            prop_obj = get_property_docstring_dict(
                prop,
                prop_name,
                f"{signature_prefix}.{prop_name}",
                is_class_method=False,
                is_property=True,
            )
            if prop_obj["description"] == "":
                print(f"Missing docstring: {prop_name}")
                continue
            description["properties"].append(prop_obj)

        description["source"] = get_github_source(obj)

    else:
        # Get the function's signature without annotations
        arguments = get_sig_string_without_annots(obj)
        # Set the function's signature. If obj is a property, no need to add parentheses
        description["signature"] = (
            f"{signature_prefix}.{objname}({arguments})"
            if not is_property
            else f"{signature_prefix}.{objname}"
        )

        # Remove _ from the start of static component function names
        if objname.startswith("_"):
            description["name"] = objname.lstrip("_")
            description[
                "signature"
            ] = f'{signature_prefix}.{description["name"]}({arguments})'

        # Edge case for .clear() method on st.experimental_memo, st.experimental_singleton, st.cache_data, and st.cache_resource
        # Prepend either "experimental_[memo | singleton]." or "cache_[data | resource]." to the name "clear"
        if any(
            x in signature_prefix
            for x in ["experimental", "cache_data", "cache_resource"]
        ):
            description["name"] = f"{signature_prefix}.{objname}".lstrip("st.")

    # If there is a docstring, process it
    if docstring:
        # Mutate `description` dictionary
        parse_docstring(obj, docstring, description, is_class, is_class_method, is_property)

    return description


def get_function_docstring_dict(
    func, funcname, signature_prefix, is_class_method=False
):
    """Returns a dictionary containing the docstring information for a given function."""
    if is_class_method:
        docstring_dict = get_docstring_dict(
            func,
            funcname,
            signature_prefix,
            is_class=False,
            is_class_method=True,
            is_property=False,
        )
        docstring_dict["description"] = docstring_dict["description"].split("\n")[0]
        return docstring_dict

    return get_docstring_dict(func, funcname, signature_prefix, is_class=False)

def get_sig_string_without_annots(func):
    """Returns a string representation of the function signature without annotations."""
    if not callable(func):
        return ""
    # Check if the function is a bound method
    if isinstance(func, types.MethodType):
        # Get the signature of the function object being bound
        sig = inspect.signature(func.__func__)
    else:
        # Get the signature of the function
        sig = inspect.signature(func)
    # Initialize an empty list to store the arguments
    args = []
    # Initialize a variable to store the previous parameter
    prev = None

    # Iterate through the parameters of the function
    for name, param in sig.parameters.items():
        # Skip the "self" parameter for class methods
        if name == "self":
            continue
        # Skip private parameters that are for internal use
        if name.startswith("_"):
            continue

        # Insert "/" if the previous param was the last positional-only param
        if (prev is not None) and (prev.kind is param.POSITIONAL_ONLY):
            if param.kind is not param.POSITIONAL_ONLY:
                args.append("/")
        # Insert "*" if this is the first keyword-only argument
        if param.kind is param.KEYWORD_ONLY:
            if (prev is not None) and (prev.kind is prev.VAR_POSITIONAL):
                pass
            elif (prev is None) or (prev.kind is not prev.KEYWORD_ONLY):
                    args.append("*")

        # If the parameter has a default value, format it accordingly
        if param.default != inspect._empty:
            if type(param.default) is str:
                def_value = f'"{param.default}"'
            elif type(param.default) is type or callable(param.default):
                def_value = f"special_internal_function"
            else:
                # A module default, like st.help's obj=streamlit, would
                # otherwise print its repr with a local file path.
                def_value = utils.normalize_module_reprs(f"{param.default}")

            args.append(f"{name}={def_value}")

        # If the parameter is a variable positional argument, format it with '*' in front
        elif param.kind is param.VAR_POSITIONAL:
            args.append(f"*{name}")

        # If the parameter is a variable keyword argument, format it with '**' in front
        elif param.kind is param.VAR_KEYWORD:
            args.append(f"**{name}")

        # Otherwise, just append the parameter name
        else:
            args.append(name)

        # Set the current parameter as the previous one for the next iteration
        prev = param
    
    # Edge case: append "/" if all parameters were positional-only
    if (prev is not None) and (prev.kind is param.POSITIONAL_ONLY):
        args.append("/")

    # Return the formatted argument string
    return ", ".join(args)


def get_obj_docstring_dict(obj, key_prefix, signature_prefix, only_include=None):
    """Recursively get the docstring dict for an object and its members. Returns a dict of dicts containing the docstring info for each member."""

    # Initialize empty dictionary to store function/method/property metadata
    obj_docstring_dict = {}
    if DEBUG > 1:
        print(f"Looping through {obj}")

    # Iterate over the names of the members of the object
    for membername in dir(obj):
        if DEBUG > 1:
            print(f"Looking up {membername}")

        # Skip members starting with an underscore
        if membername.startswith("_"):
            continue

        # Skip members that are not included in only_include
        if only_include is not None and membername not in only_include:
            continue

        # Get the member object using its name
        member = getattr(obj, membername)

        # Skip non-element or block classes in element tree
        if obj == element_tree:
            if not inspect.isclass(member):
                continue
            if not (
                issubclass(member, element_tree.Widget)
                or member == element_tree.Element
            ):
                continue

        if obj == componentsv2:
            if membername in [
                "StreamlitAPIException"
            ]:
                continue

        # AppTestError is an exception class, which has no introspectable
        # signature. Skip it like StreamlitAPIException above.
        if obj == streamlit.testing.v1:
            if membername in [
                "AppTestError"
            ]:
                continue

        # Check if the member is a property
        is_property = isinstance(member, property)
        if is_property:
            member_docstring_dict = get_docstring_dict(
                member,
                membername,
                signature_prefix,
                is_class=False,
                is_class_method=False,
                is_property=True,
            )
            # Strip "." in case key_prefix==""
            fullname = f"{key_prefix}.{membername}".strip(".")
            obj_docstring_dict[fullname] = member_docstring_dict
        else:
            # Skip members that are not callable
            if not callable(member):
                continue

            # memo and singleton are callable objects rather than functions
            # See: https://github.com/streamlit/streamlit/pull/4263
            # Replace the member with its decorator object
            while member in streamlit.runtime.caching.__dict__.values():
                member = member._decorator

            # Create the full name of the member using key_prefix and membername
            # Strip "." in case key_prefix==""
            fullname = f"{key_prefix}.{membername}".strip(".")

            # Call get_function_docstring_dict to get metadata of the current member
            is_class = inspect.isclass(
                member
            )  # or isinstance(member, streamlit.elements.lib.column_types.ColumnConfigAPI)
            is_property = isinstance(member, property)
            if is_class:
                is_class_method = False
            else:
                is_class_method = (
                    inspect.ismethod(member) and member.__self__ is not None
                )

            member_docstring_dict = get_docstring_dict(
                member,
                membername,
                signature_prefix,
                is_class,
                is_class_method,
                is_property,
            )

        # Add the extracted metadata to obj_docstring_dict if the object is
        # local to streamlit (source is an empty string when the object is inherited)
        if "source" not in member_docstring_dict:
            print(f"No source for {key_prefix}.{membername}") # Unexpected
        elif member_docstring_dict["source"]:
            obj_docstring_dict[fullname] = member_docstring_dict

    return obj_docstring_dict


def get_streamlit_docstring_dict():
    """Get the docstring dict for the streamlit module and its members. Returns a dict of dicts containing the docstring info for each member."""

    obj_key = {
        streamlit: ["streamlit", "st"],
        streamlit.runtime.caching.cache_data_api.CacheDataAPI: [
            "streamlit.cache_data",
            "st.cache_data",
        ],
        streamlit.runtime.caching.cache_resource_api.CacheResourceAPI: [
            "streamlit.cache_resource",
            "st.cache_resource",
        ],
        streamlit.runtime.state.query_params_proxy.QueryParamsProxy: [
            "streamlit.query_params", 
            "st.query_params",
        ],
        streamlit.connections: ["streamlit.connections", "st.connections"],
        streamlit.connections.SQLConnection: [
            "streamlit.connections.SQLConnection",
            "SQLConnection",
        ],
        streamlit.connections.SnowflakeConnection: [
            "streamlit.connections.SnowflakeConnection",
            "SnowflakeConnection",
        ],
        streamlit.connections.ExperimentalBaseConnection: [
            "streamlit.connections.ExperimentalBaseConnection",
            "ExperimentalBaseConnection",
        ],
        streamlit.connections.BaseConnection: [
            "streamlit.connections.BaseConnection",
            "BaseConnection",
        ],
        streamlit.column_config: ["streamlit.column_config", "st.column_config"],
        componentsv1: ["streamlit.components.v1", "st.components.v1"],
        componentsv2: ["streamlit.components.v2", "st.components.v2"],
        StatusContainer: ["StatusContainer", "StatusContainer", ["update"]], # Only store docstring for StatusContainer.update
        GridContainer: ["GridContainer", "GridContainer", ["cell"]], # Only store docstring for GridContainer.cell
        CardContainer: ["CardContainer", "CardContainer", ["header_extras"]], # Only store docstring for CardContainer.header_extras
        streamlit.testing.v1: ["streamlit.testing.v1", "st.testing.v1"],
        AppTest: ["AppTest", "AppTest"],
        element_tree: [
            "streamlit.testing.v1.element_tree",
            "st.testing.v1.element_tree",
        ],
        streamlit.user_info.UserInfoProxy: ["streamlit.user", "st.user"],
        streamlit.runtime.context.ContextProxy: ["context", "context"],
        CachedFunc: ["CachedFunc", "CachedFunc"],
        page: ["", "", ["StreamlitPage"]],
        StreamlitPage: ["StreamlitPage", "StreamlitPage"],
    }
    proxy_obj_key = {
        streamlit.user_info.UserInfoProxy: ["streamlit.user", "st.user"],
        streamlit.runtime.context.ContextProxy: ["streamlit.context", "st.context"],
    }
    interfaces = {
        ComponentRenderer: ["ComponentRenderer", "ComponentRenderer"],
    }
    attribute_dicts = {
        PlotlyState: ["PlotlyState", "PlotlyState"],
        PlotlySelectionState: ["PlotlySelectionState", "PlotlySelectionState"],
        VegaLiteState: ["VegaLiteState", "VegaLiteState"],
        EChartsState: ["EChartsState", "EChartsState"],
        EChartsSelectionState: ["EChartsSelectionState", "EChartsSelectionState"],
        DataframeState: ["DataframeState", "DataframeState"],
        DataframeSelectionState: ["DataframeSelectionState", "DataframeSelectionState"],
        DataEditorState: ["DataEditorState", "DataEditorState"],
        ButtonColumnClickState: ["ButtonColumnClickState", "ButtonColumnClickState"],
        ChatInputValue: ["ChatInputValue", "ChatInputValue"],
        UploadedFile: ["UploadedFile", "UploadedFile"],
        PydeckState: ["PydeckState", "PydeckState"],
        PydeckSelectionState: ["PydeckSelectionState", "PydeckSelectionState"],
        BidiComponentResult: ["BidiComponentResult", "BidiComponentResult"],
        streamlit.user_info.TokensProxy: ["TokensProxy", "TokensProxy"],
        TabContainer: ["TabContainer", "TabContainer"],
        ExpanderContainer: ["ExpanderContainer", "ExpanderContainer"],
        PopoverContainer: ["PopoverContainer", "PopoverContainer"]
    }

    module_docstring_dict = {}
    for obj, key in obj_key.items():
        if DEBUG:
            print(f"Fetching {obj}")
        module_docstring_dict.update(get_obj_docstring_dict(obj, *key))
    # Proxy objects
    for obj, key in proxy_obj_key.items():
        if DEBUG:
            print(f"Fetching {obj}")
        member_docstring_dict = get_docstring_dict(
                obj, #member
                key[0].split(".")[-1], #membername
                "st", #signature_prefix
                True, #isClass
                False, #is_class_method
                False, #is_property
            )
        module_docstring_dict.update({key[0]: member_docstring_dict})
    # Interfaces
    for obj, key in interfaces.items():
        if DEBUG:
            print(f"Fetching {obj}")
        member_docstring_dict = get_docstring_dict(
                obj, #member
                key[0], #membername
                "", #signature_prefix
                True, #isClass
                False, #is_class_method
                False, #is_property
            )
        member_docstring_dict["is_interface"] = True
        module_docstring_dict.update({key[0]: member_docstring_dict})
    # Attribute dicts
    for obj, key in attribute_dicts.items():
        if DEBUG:
            print(f"Fetching {obj}")
        docstring = getattr(obj, "__doc__", "")
        member_docstring_dict = get_attribute_dict_dict(obj, key[0].split(".")[-1])
        member_docstring_dict["is_attribute_dict"] = True
        module_docstring_dict.update({key[0]: member_docstring_dict})

    return module_docstring_dict

if __name__ == "__main__":
    if len(sys.argv) > 1:
        VERSION = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2].isnumeric():
        DEBUG = int(sys.argv[2])
    data = get_streamlit_docstring_dict()
    data.pop("streamlit.bokeh_chart", None) # Docstring exists with no functionality, remove from docs
    utils.write_to_existing_dict(VERSION, data)

DataClay
========

DDS optionally supports DataClay as a distributed storage backend, which is tightly integrated with the PyCOMPSs programming model. 

This approach provides transparent access to persistent, distributed data while preserving the original application logic. From the user’s perspective, no code refactoring is required, as DataClay is initialized and managed exclusively by the execution script at runtime. Consequently, DDS applications can exploit distributed storage features in a fully decoupled and non-intrusive manner.

Usage
-----
To make use of the dataClay storage add these options to the runcompss function
```
    runcompss \
    -g \
    --log_level=off \
    --pythonpath=${FOLDER}/src \
    --storage_impl=dataclay \
    --storage_conf=${FOLDER}/storage_props.cfg \
    --keep_workingdir \
    -d \
    
```

And call your script with the "--use_storage" argument

```
    ${FOLDER}/<script>.py --use_storage
```
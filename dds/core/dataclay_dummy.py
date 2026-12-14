#!/usr/bin/env python3
#
#  Copyright 2002-2024 Barcelona Supercomputing Center (www.bsc.es)
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.
#
# -*- coding: utf-8 -*-

"""Dummy dataClay backend used when the dataclay package is not installed.

It provides the same interface as the dataclay package so that DDS can be
imported and used without a dataClay backend. Partitions are then kept as
plain in-memory objects attributes instead of persistent dataClay objects,
and active methods behave as regular methods.
"""


class DataClayObject:
    """Plain stand-in for dataclay.DataClayObject."""

    def make_persistent(self):
        """No-op replacement of dataClay's make_persistent."""


def activemethod(func):
    """Identity decorator replacing dataClay's activemethod."""
    return func

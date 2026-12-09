"""
The AppClient class provides a simple interface to the igus Robot Control App Interface.
"""

from io import BufferedReader
from queue import Queue
import sys
from threading import Thread, Lock
import threading
import time
from typing import List
import grpc
from google.protobuf.internal import containers as protobufContainers

from src.irc_app.DataTypes.UserFrame import UserFrame, UserFrameFromGrpc
from src.irc_app.RobotProgram.Command.Command import ICommand
from .DataTypes.DirectoryContent import DirectoryContent, DirectoryContentFromGrcp
from .DataTypes.Statistics import Statistics, StatisticsFromGrpc
from .DataTypes.Matrix44 import Matrix44, Matrix44FromGrpc
from .DataTypes.ProgramVariable import (
    MakePositionVariableBoth,
    MakePositionVariableCartesian,
    MakePositionVariableJoint,
)
from .DataTypes.ProgramVariable import ProgramVariable, NumberVariable, PositionVariable
from .DataTypes.SystemInfo import SystemInfo, SystemInfoFromGrpc
from .DataTypes.RobotState import RobotState, RobotStateFromGrpc
from .DataTypes.MotionState import MotionState, MotionStateFromGrpc
from .DataTypes.LicenseInfo import LicenseInfo, LicenseInfoFromGrpc
from .rpc import robotcontrolapp_pb2
from .rpc.robotcontrolapp_pb2_grpc import RobotControlAppStub

__version__ = "15.2.0"
"""The app API version is equal to the minimum supported Robot Control version"""


class NotConnectedException(RuntimeError):
    """not connected"""


class AppClient:
    """This class is the interface between GRPC and the app logic."""

    # Constructor, arguments are the name of the app and the target socket
    def __init__(self, appName: str, target: str):
        versionSplit = __version__.split(".")
        self.VERSION_MAJOR_MIN = int(versionSplit[0])
        """Minimum required major version of the RobotControl Core"""
        self.VERSION_MINOR_MIN = int(versionSplit[1])
        """Minimum required minor version of the RobotControl Core"""
        self.VERSION_PATCH_MIN = int(versionSplit[2])
        """Minimum required patch version of the RobotControl Core"""

        self.logDebug = False
        """If set true additional output is written to stdout"""

        self.__appName = appName
        """Name of the app"""
        self.__targetSocket = target
        self.__grpcChannel = grpc.insecure_channel(self.__targetSocket)
        self.__grpcStub = RobotControlAppStub(self.__grpcChannel)
        """GRPC client stub: This is the generated GRPC client interface."""
        self.__stopThreads = True
        """Set this to true to request the threads to Stop"""
        self.__queuedUIUpdates = robotcontrolapp_pb2.AppAction()
        """UI updates are queued here"""
        self.__queuedUIUpdatesMutex = Lock()
        """Mutex for adding UI updates to the queue"""

    def __enter__(self):
        pass  # do nothing

    def __exit__(self, type, value, traceback):
        self.Disconnect()

    def __del__(self):
        self.Disconnect()

    def GetAppName(self) -> str:
        """Gets the name of the app"""
        return self.__appName

    def Connect(self):
        """Connects the app"""
        if not self.IsConnected():
            if self.logDebug:
                print("Connecting app '" + self.__appName + "'")
            self.__stopThreads = False

            # clear queue
            self.__actionsQueue = Queue()

            try:
                # Send an empty action at startup (this is queued and sent later by the thread)
                self.SendAction(robotcontrolapp_pb2.AppAction())

                # Start threads
                self.__receivedActions = self.__grpcStub.RecieveActions(
                    iter(self.__actionsQueue.get, None)
                )
                self.__eventReaderThread = Thread(target=self.EventReaderThread)
                self.__eventReaderThread.start()

                self.SendCapabilities()
                systemInfo = self.GetSystemInfo()
                if not self.CheckCoreVersion(systemInfo):
                    print(
                        f"WARNING: The connected robot does not support all features of this app API "
                        f"(V{systemInfo.versionMajor}.{systemInfo.versionMinor}.{systemInfo.versionPatch} "
                        f"< V{self.VERSION_MAJOR_MIN}.{self.VERSION_MINOR_MIN}.{self.VERSION_PATCH_MIN}). "
                        f"This app may not work correctly."
                    )
            except Exception:
                self.Disconnect()
                raise
        else:
            print(
                f"Connect requested for app '{self.GetAppName()}' but it is still connected. Please call disconnect first!",
                file=sys.stderr,
            )

    def Disconnect(self):
        """Disconnects the app"""
        if self.IsConnected():
            if self.logDebug:
                print(f"Disconnecting app '{self.GetAppName()}'")

            self.__stopThreads = True
            self.__grpcChannel.close()
            if threading.current_thread != self.__eventReaderThread:
                self.__eventReaderThread.join()

            if self.logDebug:
                print(f"App '{self.GetAppName()}' disconnected")

    def IsConnected(self) -> bool:
        """Gets the connection state"""
        return not self.__stopThreads

    def SendAction(self, action: robotcontrolapp_pb2.AppAction):
        """Queues an action to be sent to the robot control"""
        action.app_name = self.GetAppName()
        self.__actionsQueue.put(action)

    def EventReaderThread(self):
        """This thread handles reading the received actions"""
        try:
            while not self.__stopThreads:
                receivedAction = self.__receivedActions.next()

                if len(receivedAction.ui_updates) > 0:
                    self._UiUpdateHandler(receivedAction.ui_updates)

                if len(receivedAction.function.name) > 0:
                    self._AppFunctionHandler(receivedAction.function)

                if receivedAction.HasField("disconnect_request"):
                    print(
                        f"Server requested disconnect, reason: {receivedAction.disconnect_request.reason}",
                        file=sys.stderr,
                    )
                    self.__stopThreads = True
                    return
        except grpc._channel._MultiThreadedRendezvous as ex:
            # Print error only if we did not disconnect first
            if not self.__stopThreads:
                print(f"App '{self.GetAppName()}' lost connection: {ex.details()}")
                self.__stopThreads = True

    def GetTCP(self) -> Matrix44:
        """Gets the tool center point position and orientation"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.GetTCPRequest()
        request.app_name = self.GetAppName()
        response = self.__grpcStub.GetTCP(request)
        return Matrix44FromGrpc(response)

    def GetProgramVariable(self, variableName: str) -> ProgramVariable:
        """
        Gets the program variable, throws exception on error, e.g. if the variable does not exist
        Parameters:
            variableName: name of the variable
        Returns:
            NumberVariable or PositionVariable
        """
        if len(variableName) == 0:
            raise RuntimeError("requested variable with empty name")

        names = {variableName}
        result = self.GetProgramVariables(names)
        if variableName in result:
            return result[variableName]

        raise RuntimeError(
            f"failed to get variable '{variableName}': variable does not exist"
        )

    def GetNumberVariable(self, variableName: str) -> NumberVariable:
        """
        Gets the given number variable, throws on error, e.g. if the variable does not exist or is of a different type
        Parameters:
            variableName: name of the variable
        Returns:
            number variable
        """
        variable = self.GetProgramVariable(variableName)
        if not isinstance(variable, NumberVariable):
            raise RuntimeError(
                f"requested variable '{variableName}' is no number variable"
            )
        return variable

    def GetPositionVariable(self, variableName: str) -> PositionVariable:
        """
        Gets the given position variable, throws on error, e.g. if the variable does not exist or is of a different type
        Parameters:
            variableName: name of the variable
        Returns:
            position variable
        """
        variable = self.GetProgramVariable(variableName)
        if not isinstance(variable, PositionVariable):
            raise RuntimeError(
                f"requested variable '{variableName}' is no position variable"
            )
        return variable

    def GetProgramVariables(
        self, variableNames: set[str]
    ) -> dict[str, ProgramVariable]:
        """
        Gets program variables
        Parameters:
            variableNames: set of program variables to request
        Returns:
            map of program variables, key is the variable name
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ProgramVariablesRequest()
        request.app_name = self.GetAppName()
        for variableName in variableNames:
            if len(variableName) > 0:
                request.variable_names.append(variableName)

        resultVariables = dict()
        for grpcVariable in self.__grpcStub.GetProgramVariables(request):
            if grpcVariable.HasField("number"):
                resultVariables[grpcVariable.name] = NumberVariable(
                    grpcVariable.name, grpcVariable.number
                )
            elif grpcVariable.HasField("position"):
                if grpcVariable.position.HasField("robot_joints"):
                    resultVariables[grpcVariable.name] = MakePositionVariableJoint(
                        grpcVariable.name,
                        grpcVariable.position.robot_joints.joints,
                        grpcVariable.position.external_joints,
                    )
                elif grpcVariable.position.HasField("both"):
                    cartesian = Matrix44FromGrpc(grpcVariable.position.both.cartesian)
                    resultVariables[grpcVariable.name] = MakePositionVariableBoth(
                        grpcVariable.name,
                        cartesian,
                        grpcVariable.position.both.robot_joints.joints,
                        grpcVariable.position.external_joints,
                    )
                elif grpcVariable.position.HasField("cartesian"):
                    cartesian = Matrix44FromGrpc(grpcVariable.position.cartesian)
                    resultVariables[grpcVariable.name] = MakePositionVariableCartesian(
                        grpcVariable.name,
                        cartesian,
                        grpcVariable.position.external_joints,
                    )
        return resultVariables

    def SetNumberVariable(self, name: str, value: float):
        """
        Sets a number variable
        Parameters:
            name: name of the variable
            value: value to set
        """
        if not self.IsConnected():
            raise NotConnectedException()
        if not name:
            raise RuntimeError("empty variable name")
        if " " in name:
            raise RuntimeError("space in variable name")

        request = robotcontrolapp_pb2.SetProgramVariablesRequest()
        request.app_name = self.GetAppName()
        variable = request.variables.add()
        variable.name = name
        variable.number = value
        self.__grpcStub.SetProgramVariables(request)

    def SetPositionVariableJoints(
        self,
        name: str,
        a1: float,
        a2: float,
        a3: float,
        a4: float,
        a5: float,
        a6: float,
        e1: float,
        e2: float,
        e3: float,
    ):
        """
        Sets a position variable with joint angles. The robot control will try to convert these to cartesian.
        Parameters:
            name: name of the variable
            a1: position of robot axis 1 in degrees or mm
            a2: position of robot axis 2 in degrees or mm
            a3: position of robot axis 3 in degrees or mm
            a4: position of robot axis 4 in degrees or mm
            a5: position of robot axis 5 in degrees or mm
            a6: position of robot axis 6 in degrees or mm
            e1: position of external axis 1 in degrees, mm or user defined units
            e2: position of external axis 2 in degrees, mm or user defined units
            e3: position of external axis 3 in degrees, mm or user defined units
        """
        if not self.IsConnected():
            raise NotConnectedException()
        if not name:
            raise RuntimeError("empty variable name")
        if " " in name:
            raise RuntimeError("space in variable name")

        request = robotcontrolapp_pb2.SetProgramVariablesRequest()
        request.app_name = self.GetAppName()
        variable = request.variables.add()
        variable.name = name
        variable.position.robot_joints.joints.append(a1)
        variable.position.robot_joints.joints.append(a2)
        variable.position.robot_joints.joints.append(a3)
        variable.position.robot_joints.joints.append(a4)
        variable.position.robot_joints.joints.append(a5)
        variable.position.robot_joints.joints.append(a6)
        variable.position.external_joints.append(e1)
        variable.position.external_joints.append(e2)
        variable.position.external_joints.append(e3)
        self.__grpcStub.SetProgramVariables(request)

    def SetPositionVariableCart(
        self, name: str, cartesianPosition: Matrix44, e1: float, e2: float, e3: float
    ):
        """
        Sets a position variable with a cartesian position. The robot control will try to convert this to joint angles
        Parameters:
            name: name of the variable
            cartesianPosition: cartesian position and orientation
            e1: position of external axis 1 in degrees, mm or user defined units
            e2: position of external axis 2 in degrees, mm or user defined units
            e3: position of external axis 3 in degrees, mm or user defined units
        """
        if not self.IsConnected():
            raise NotConnectedException()
        if not name:
            raise RuntimeError("empty variable name")
        if " " in name:
            raise RuntimeError("space in variable name")

        request = robotcontrolapp_pb2.SetProgramVariablesRequest()
        request.app_name = self.GetAppName()
        variable = request.variables.add()
        variable.name = name
        variable.position.cartesian.CopyFrom(cartesianPosition.ToGrpc())
        variable.position.external_joints.append(e1)
        variable.position.external_joints.append(e2)
        variable.position.external_joints.append(e3)
        self.__grpcStub.SetProgramVariables(request)

    def SetPositionVariableBoth(
        self,
        name: str,
        cartesianPosition: Matrix44,
        a1: float,
        a2: float,
        a3: float,
        a4: float,
        a5: float,
        a6: float,
        e1: float,
        e2: float,
        e3: float,
    ):
        """
        Sets a position variable with joint angles and cartesian position. Warning: joint angles and cartesian may refer to
        different positions!
        Parameters:
            name: name of the variable
            cartesianPosition: cartesian position and orientation
            a1: position of robot axis 1 in degrees or mm
            a2: position of robot axis 2 in degrees or mm
            a3: position of robot axis 3 in degrees or mm
            a4: position of robot axis 4 in degrees or mm
            a5: position of robot axis 5 in degrees or mm
            a6: position of robot axis 6 in degrees or mm
            e1: position of external axis 1 in degrees, mm or user defined units
            e2: position of external axis 2 in degrees, mm or user defined units
            e3: position of external axis 3 in degrees, mm or user defined units
        """
        if not self.IsConnected():
            raise NotConnectedException()
        if not name:
            raise RuntimeError("empty variable name")
        if " " in name:
            raise RuntimeError("space in variable name")

        request = robotcontrolapp_pb2.SetProgramVariablesRequest()
        request.app_name = self.GetAppName()
        variable = request.variables.add()
        variable.name = name
        variable.position.both.cartesian.CopyFrom(cartesianPosition.ToGrpc())
        variable.position.both.robot_joints.joints.append(a1)
        variable.position.both.robot_joints.joints.append(a2)
        variable.position.both.robot_joints.joints.append(a3)
        variable.position.both.robot_joints.joints.append(a4)
        variable.position.both.robot_joints.joints.append(a5)
        variable.position.both.robot_joints.joints.append(a6)
        variable.position.external_joints.append(e1)
        variable.position.external_joints.append(e2)
        variable.position.external_joints.append(e3)
        self.__grpcStub.SetProgramVariables(request)

    def SendFunctionDone(self, callId: int):
        """
        Announces to the robot control that the app function call finished. This allows the robot program to continue
        with the next command.
        Parameters:
            callId: function call ID from the function call request
        """
        if not self.IsConnected():
            raise NotConnectedException()

        response = robotcontrolapp_pb2.AppAction()
        response.done_functions.append(callId)
        self.SendAction(response)

    def SendFunctionFailed(self, callId: int, reason: str):
        """
        Announces to the robot control that the app function call failed. This will abort the program with an error message.
        This is supported from V14-003
        Parameters:
            callId: function call ID from the function call request
            reason: error message
        """
        if not self.IsConnected():
            raise NotConnectedException()

        response = robotcontrolapp_pb2.AppAction()
        failedFunction = robotcontrolapp_pb2.FailedFunction()
        failedFunction.call_id = callId
        failedFunction.reason = reason
        response.failed_functions.append(failedFunction)
        self.SendAction(response)

    # =========================================================================
    # Enabling / disabling motors
    # =========================================================================
    def ResetErrors(self):
        """Resets hardware errors and disables the motors"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ResetErrorsRequest()
        request.app_name = self.GetAppName()
        self.__grpcStub.ResetErrors(request)

    def EnableMotors(self):
        """Resets hardware errors and enables the motors"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.EnableMotorsRequest()
        request.app_name = self.GetAppName()
        request.enable = True
        self.__grpcStub.EnableMotors(request)

    def DisableMotors(self):
        """Disables the motors and IO"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.EnableMotorsRequest()
        request.app_name = self.GetAppName()
        request.enable = False
        self.__grpcStub.EnableMotors(request)

    # =========================================================================
    # Referencing
    # =========================================================================
    def ReferenceAllJoints(self, withReferencingProgram: bool):
        """
        Starts referencing all joints.
        Note that axes will enter position lag error when successfully referenced, this is no issue,
        simply re-enable the motors.
        Parameters:
            withReferencingProgram: if true: call referencing program after referencing, then reference again
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ReferenceJointsRequest()
        request.app_name = self.GetAppName()
        request.reference_all = True
        request.referencing_program = withReferencingProgram
        self.__grpcStub.ReferenceJoints(request)

    def ReferencingProgram(self):
        """
        Runs the referencing program, then references again. Does not reference before calling the program.
        Note that axes will enter position lag error when successfully referenced, this is no issue,
        simply re-enable the motors.
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ReferenceJointsRequest()
        request.app_name = self.GetAppName()
        request.reference_all = False
        request.referencing_program = True
        self.__grpcStub.ReferenceJoints(request)

    def ReferenceRobotJoint(self, n: int):
        """
        Starts referencing a robot joint.
        Note that axes will enter position lag error when successfully referenced, this is no issue,
        simply re-enable the motors.
        Parameters:
            n: joint number 0..5
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ReferenceJointsRequest()
        request.app_name = self.GetAppName()
        request.reference_all = False
        request.referencing_program = False
        request.reference_robot_joints.append(n)
        self.__grpcStub.ReferenceJoints(request)

    def ReferenceExternalJoint(self, n: int):
        """
        Starts referencing an external joint.
        Note that axes will enter position lag error when successfully referenced, this is no issue,
        simply re-enable the motors.
        Parameters:
            n: joint number 0..3
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ReferenceJointsRequest()
        request.app_name = self.GetAppName()
        request.reference_all = False
        request.referencing_program = False
        request.reference_external_joints.append(n)
        self.__grpcStub.ReferenceJoints(request)

    def ReferenceJoints(self, robotJoints: set[int], externalJoints: set[int]):
        """
        Starts referencing robot and external joints without delay.
        Note that axes will enter position lag error when successfully referenced, this is no issue,
        simply re-enable the motors.
        Paramters:
            robotJoints: set of robot joint numbers 0..6
            externalJoints: set of external joint numbers 0..3

        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ReferenceJointsRequest()
        request.app_name = self.GetAppName()
        request.reference_all = False
        request.referencing_program = False
        request.reference_robot_joints.extend(robotJoints)
        request.reference_external_joints.extend(externalJoints)
        self.__grpcStub.ReferenceJoints(request)

    # =========================================================================
    # Robot state
    # =========================================================================
    def GetRobotState(self) -> RobotState:
        """
        Gets the current state
        Returns:
            robot state
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.RobotStateRequest()
        request.app_name = self.GetAppName()
        return RobotStateFromGrpc(self.__grpcStub.GetRobotState(request))

    def SetDigitalInput(self, number: int, state: bool):
        """
        Sets the state of a digital input (only in simulation)
        Parameters:
            number: input number (0-63)
            state: target state
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.IOStateRequest()
        din = request.DIns.add()
        din.id = number
        if state:
            din.state = robotcontrolapp_pb2.DIOState.HIGH
        else:
            din.state = robotcontrolapp_pb2.DIOState.LOW

        request.app_name = self.GetAppName()
        self.__grpcStub.SetIOState(request)

    def SetDigitalInputs(self, inputs: dict):
        """
        Sets the states of the digital inputs (only in simulation). This bundles all changes in one request.
        Parameters:
            inputs: map of digital inputs to set. First element of each tuple is the signal number (0..99),
                the second element is the requested state (boolean).
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.IOStateRequest()
        for key, state in inputs.items():
            din = request.DIns.add()
            din.id = key
            if state:
                din.state = robotcontrolapp_pb2.DIOState.HIGH
            else:
                din.state = robotcontrolapp_pb2.DIOState.LOW

        request.app_name = self.GetAppName()
        self.__grpcStub.SetIOState(request)

    def SetDigitalOutput(self, number: int, state: bool):
        """
        Sets the state of a digital output (only in simulation)
        Parameters:
            number: input number (0-63)
            state: target state
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.IOStateRequest()
        dout = request.DOuts.add()
        dout.id = number
        if state:
            dout.target_state = robotcontrolapp_pb2.DIOState.HIGH
        else:
            dout.target_state = robotcontrolapp_pb2.DIOState.LOW

        request.app_name = self.GetAppName()
        self.__grpcStub.SetIOState(request)

    def SetDigitalOutputs(self, outputs: dict):
        """
        Sets the states of the digital outputs. This bundles all changes in one request.
        Parameters:
            outputs: map of digital outputs to set. First element of each tuple is the signal number (0..99),
                the second element is the requested state (boolean).
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.IOStateRequest()
        for key, state in outputs.items():
            dout = request.DOuts.add()
            dout.id = key
            if state:
                dout.target_state = robotcontrolapp_pb2.DIOState.HIGH
            else:
                dout.target_state = robotcontrolapp_pb2.DIOState.LOW

        request.app_name = self.GetAppName()
        self.__grpcStub.SetIOState(request)

    def SetGlobalSignal(self, number: int, state: bool):
        """
        Sets the state of a global signal (only in simulation)
        Parameters:
            number: input number (0-63)
            state: target state
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.IOStateRequest()
        gsig = request.GSigs.add()
        gsig.id = number
        if state:
            gsig.target_state = robotcontrolapp_pb2.DIOState.HIGH
        else:
            gsig.target_state = robotcontrolapp_pb2.DIOState.LOW

        request.app_name = self.GetAppName()
        self.__grpcStub.SetIOState(request)

    def SetGlobalSignals(self, signals: dict):
        """
        Sets the states of the global signals. This bundles all changes in one request.
        Parameters:
            signals: Set of tuples: first element of each tuple is the signal number (0..99), the second element is the
                requested state (boolean)
            signals: map of global signals to set. First element of each tuple is the signal number (0..99), the second
                element is the requested state (boolean).
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.IOStateRequest()
        for key, state in signals.items():
            gsig = request.GSigs.add()
            gsig.id = key
            if state:
                gsig.target_state = robotcontrolapp_pb2.DIOState.HIGH
            else:
                gsig.target_state = robotcontrolapp_pb2.DIOState.LOW

        request.app_name = self.GetAppName()
        self.__grpcStub.SetIOState(request)

    def GetMotionState(self) -> MotionState:
        """Gets the current motion state (program execution etc)"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.GetMotionStateRequest()
        request.app_name = self.GetAppName()
        return MotionStateFromGrpc(self.__grpcStub.GetMotionState(request))

    def LoadMotionProgram(self, program: str) -> MotionState:
        """
        Loads a motion program synchronously
        Parameters:
            program: program to load, relative to the Data/Programs directory
        Returns:
            motion state, check request_successful and motionProgram.mainProgram for success
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MotionInterpolatorRequest()
        request.app_name = self.GetAppName()
        request.main_program = program
        return MotionStateFromGrpc(self.__grpcStub.SetMotionInterpolator(request))

    def UnloadMotionProgram(self) -> MotionState:
        """
        Unloads the motion program
        Returns:
            motion state after executing the command
        """
        return self.LoadMotionProgram("")

    def SetMotionProgramRunState(
        self, replayMode: robotcontrolapp_pb2.RunState
    ) -> MotionState:
        """
        Sets the run state (start / stop / pause) of the motion program
        Parameters:
            replayMode: replay mode to set
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MotionInterpolatorRequest()
        request.app_name = self.GetAppName()
        request.runstate = replayMode
        return MotionStateFromGrpc(self.__grpcStub.SetMotionInterpolator(request))

    def StartMotionProgram(self) -> MotionState:
        """
        Starts or continues the motion program
        Returns:
            motion state after executing the command
        """
        return self.SetMotionProgramRunState(robotcontrolapp_pb2.RunState.RUNNING)

    # def StartMotionProgramAt(self, commandIdx: int, subProgram: str) -> MotionState:
    #     """
    #     Pauses the motion program at a specific command. Note: if you pass a program that is not loaded as main or
    #     sub-program it will be loaded as main
    #     """
    #     if not self.IsConnected():
    #         raise NotConnectedException()

    #     request = robotcontrolapp_pb2.MotionInterpolatorRequest()
    #     request.app_name = self.GetAppName()
    #     request.runstate = robotcontrolapp_pb2.RunState.RUNNING
    #     request.start_at.program = subProgram
    #     request.start_at.command = commandIdx
    #     return MotionStateFromGrpc(self.__grpcStub.SetMotionInterpolator(request))

    def PauseMotionProgram(self) -> MotionState:
        """
        Pauses the motion program
        Returns:
            motion state after executing the command
        """
        return self.SetMotionProgramRunState(robotcontrolapp_pb2.RunState.PAUSED)

    def StopMotionProgram(self) -> MotionState:
        """
        Stops the motion program
        Returns:
            motion state after executing the command
        """
        return self.SetMotionProgramRunState(robotcontrolapp_pb2.RunState.NOT_RUNNING)

    def SetMotionProgramReplayMode(
        self, replayMode: robotcontrolapp_pb2.ReplayMode
    ) -> MotionState:
        """
        Sets the replay mode (single / repeat / step) of the motion program
        Parameters:
            replayMode: replay mode to set
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MotionInterpolatorRequest()
        request.app_name = self.GetAppName()
        request.replay_mode = replayMode
        return MotionStateFromGrpc(self.__grpcStub.SetMotionInterpolator(request))

    def SetMotionProgramSingle(self) -> MotionState:
        """
        Sets the motion program to run once
        Returns:
            motion state after executing the command
        """
        return self.SetMotionProgramReplayMode(robotcontrolapp_pb2.ReplayMode.SINGLE)

    def SetMotionProgramRepeat(self) -> MotionState:
        """
        Sets the motion program to repeat
        Returns:
            motion state after executing the command
        """
        return self.SetMotionProgramReplayMode(robotcontrolapp_pb2.ReplayMode.REPEAT)

    def SetMotionProgramStep(self) -> MotionState:
        """
        Sets the motion program to pause after each step
        Returns:
            motion state after executing the command
        """
        return self.SetMotionProgramReplayMode(robotcontrolapp_pb2.ReplayMode.STEP)

    def LoadLogicProgram(self, program: str) -> MotionState:
        """
        Loads and starts a logic program synchronously
        Parameters:
            program: program to load, relative to the Data/Programs directory
        Returns:
            motion state, check request_successful and logicProgram.mainProgram for success
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.LogicInterpolatorRequest()
        request.app_name = self.GetAppName()
        request.main_program = program
        return MotionStateFromGrpc(self.__grpcStub.SetLogicInterpolator(request))

    def UnloadLogicProgram(self) -> MotionState:
        """
        Unloads the logic program
        Returns:
            motion state after executing the command
        """
        return self.LoadLogicProgram("")

    def MoveToJoint(
        self,
        velocityPercent: float,
        acceleration: float,
        a1: float,
        a2: float,
        a3: float,
        a4: float,
        a5: float,
        a6: float,
        e1: float,
        e2: float,
        e3: float,
    ) -> MotionState:
        """
        Starts a joint motion to the given position
        Parameters:
            velocityPercent: velocity in percent, 0.0..100.0
            acceleration: acceleration in percent, 0.0..100.0, negative values result in default value 40%
            a1: A1 target in degrees or mm
            a2: A2 target in degrees or mm
            a3: A3 target in degrees or mm
            a4: A4 target in degrees or mm
            a5: A5 target in degrees or mm
            a6: A6 target in degrees or mm
            e1: E1 target in degrees, mm or user defined units
            e2: E2 target in degrees, mm or user defined units
            e3: E3 target in degrees, mm or user defined units
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MoveToRequest()
        request.app_name = self.GetAppName()
        request.joint.velocity = velocityPercent
        request.joint.acceleration = acceleration
        request.joint.robot_joints.append(a1)
        request.joint.robot_joints.append(a2)
        request.joint.robot_joints.append(a3)
        request.joint.robot_joints.append(a4)
        request.joint.robot_joints.append(a5)
        request.joint.robot_joints.append(a6)
        request.joint.external_joints.append(e1)
        request.joint.external_joints.append(e2)
        request.joint.external_joints.append(e3)
        return MotionStateFromGrpc(self.__grpcStub.MoveTo(request))

    def MoveToJointRelative(
        self,
        velocityPercent: float,
        acceleration: float,
        a1: float,
        a2: float,
        a3: float,
        a4: float,
        a5: float,
        a6: float,
        e1: float,
        e2: float,
        e3: float,
    ) -> MotionState:
        """
        Starts a relative joint motion to the given position
        Parameters:
            velocityPercent: velocity in percent, 0.0..100.0
            acceleration: acceleration in percent, 0.0..100.0, negative values result in default value 40%
            a1: A1 target in degrees or mm
            a2: A2 target in degrees or mm
            a3: A3 target in degrees or mm
            a4: A4 target in degrees or mm
            a5: A5 target in degrees or mm
            a6: A6 target in degrees or mm
            e1: E1 target in degrees, mm or user defined units
            e2: E2 target in degrees, mm or user defined units
            e3: E3 target in degrees, mm or user defined units
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MoveToRequest()
        request.app_name = self.GetAppName()
        request.joint_relative.velocity = velocityPercent
        request.joint_relative.acceleration = acceleration
        request.joint_relative.robot_joints.append(a1)
        request.joint_relative.robot_joints.append(a2)
        request.joint_relative.robot_joints.append(a3)
        request.joint_relative.robot_joints.append(a4)
        request.joint_relative.robot_joints.append(a5)
        request.joint_relative.robot_joints.append(a6)
        request.joint_relative.external_joints.append(e1)
        request.joint_relative.external_joints.append(e2)
        request.joint_relative.external_joints.append(e3)
        return MotionStateFromGrpc(self.__grpcStub.MoveTo(request))

    def MoveToLinear(
        self,
        velocityMms: float,
        acceleration: float,
        x: float,
        y: float,
        z: float,
        a: float,
        b: float,
        c: float,
        e1: float,
        e2: float,
        e3: float,
        frame: str,
    ) -> MotionState:
        """
        Starts a linear motion to the given position
        Parameters:
            velocityMms: velocity in mm/s
            acceleration: acceleration in percent, 0.0..100.0, negative values result in default value 40%
            x: X position in mm
            y: Y position in mm
            z: Z position in mm
            a: A orientation in mm
            b: B orientation in mm
            c: C orientation in mm
            e1: E1 target in degrees, mm or user defined units
            e2: E2 target in degrees, mm or user defined units
            e3: E3 target in degrees, mm or user defined units
            frame: user frame or empty for base frame
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MoveToRequest()
        request.app_name = self.GetAppName()
        request.cart.velocity = velocityMms
        request.cart.acceleration = acceleration
        request.cart.position.x = x
        request.cart.position.y = y
        request.cart.position.z = z
        request.cart.orientation.x = a
        request.cart.orientation.y = b
        request.cart.orientation.z = c
        request.cart.external_joints.append(e1)
        request.cart.external_joints.append(e2)
        request.cart.external_joints.append(e3)
        request.cart.frame = frame
        return MotionStateFromGrpc(self.__grpcStub.MoveTo(request))

    def MoveToLinearRelativeBase(
        self,
        velocityMms: float,
        acceleration: float,
        x: float,
        y: float,
        z: float,
        a: float,
        b: float,
        c: float,
        e1: float,
        e2: float,
        e3: float,
        frame: str,
    ) -> MotionState:
        """
        Starts a linear motion to the given position
        Parameters:
            velocityMms: velocity in mm/s
            acceleration: acceleration in percent, 0.0..100.0, negative values result in default value 40%
            x: X position in mm
            y: Y position in mm
            z: Z position in mm
            a: A orientation in mm, currently not used
            b: B orientation in mm, currently not used
            c: C orientation in mm, currently not used
            e1: E1 target in degrees, mm or user defined units
            e2: E2 target in degrees, mm or user defined units
            e3: E3 target in degrees, mm or user defined units
            frame: user frame or empty for base frame
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MoveToRequest()
        request.app_name = self.GetAppName()
        request.cart_relative_base.velocity = velocityMms
        request.cart_relative_base.acceleration = acceleration
        request.cart_relative_base.position.x = x
        request.cart_relative_base.position.y = y
        request.cart_relative_base.position.z = z
        request.cart_relative_base.orientation.x = a
        request.cart_relative_base.orientation.y = b
        request.cart_relative_base.orientation.z = c
        request.cart_relative_base.external_joints.append(e1)
        request.cart_relative_base.external_joints.append(e2)
        request.cart_relative_base.external_joints.append(e3)
        request.cart_relative_base.frame = frame
        return MotionStateFromGrpc(self.__grpcStub.MoveTo(request))

    def MoveToLinearRelativeTool(
        self,
        velocityMms: float,
        acceleration: float,
        x: float,
        y: float,
        z: float,
        a: float,
        b: float,
        c: float,
        e1: float,
        e2: float,
        e3: float,
    ) -> MotionState:
        """
        Starts a linear motion to the given position
        Parameters:
        velocityMms: velocity in mm/s
            acceleration: acceleration in percent, 0.0..100.0, negative values result in default value 40%
            x: X position in mm
            y: Y position in mm
            z: Z position in mm
            a: A orientation in mm, currently not used
            b: B orientation in mm, currently not used
            c: C orientation in mm, currently not used
            e1: E1 target in degrees, mm or user defined units
            e2: E2 target in degrees, mm or user defined units
            e3: E3 target in degrees, mm or user defined units
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MoveToRequest()
        request.app_name = self.GetAppName()
        request.cart_relative_tool.velocity = velocityMms
        request.cart_relative_tool.acceleration = acceleration
        request.cart_relative_tool.position.x = x
        request.cart_relative_tool.position.y = y
        request.cart_relative_tool.position.z = z
        request.cart_relative_tool.orientation.x = a
        request.cart_relative_tool.orientation.y = b
        request.cart_relative_tool.orientation.z = c
        request.cart_relative_tool.external_joints.append(e1)
        request.cart_relative_tool.external_joints.append(e2)
        request.cart_relative_tool.external_joints.append(e3)
        return MotionStateFromGrpc(self.__grpcStub.MoveTo(request))

    def MoveToStop(self) -> MotionState:
        """
        Stops a move-to motion
        Returns:
            motion state after executing the command
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.MoveToRequest()
        request.app_name = self.GetAppName()
        request.stop.SetInParent()
        return MotionStateFromGrpc(self.__grpcStub.MoveTo(request))

    def GetTargetVelocities(self) -> tuple[float, float, float]:
        """
        Gets the velocities of external axes in velocity mode (e.g. conveyor drives etc.)
        Returns:
            tuple of the velocities of e1, e2 and e3 if in velocity mode, otherwise 0. Values are in user-defined units.
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.TargetVelocityRequest()
        request.app_name = self.GetAppName()

        e1 = 0
        e2 = 0
        e3 = 0

        response = self.__grpcStub.SetTargetVelocity(request)
        if response.HasField("velocity_e1"):
            e1 = response.velocity_e1
        if response.HasField("velocity_e2"):
            e2 = response.velocity_e2
        if response.HasField("velocity_e3"):
            e3 = response.velocity_e3

        return (e1, e2, e3)

    def SetTargetVelocities(
        self, e1: float, e2: float, e3: float
    ) -> tuple[float, float, float]:
        """
        Sets the target velocities of external axes in velocity mode. Axes that are not in velocity mode are ignored.
        Parameters:
            e1: target velocity of external axis 1 in user-defined units
            e2: target velocity of external axis 2 in user-defined units
            e3: target velocity of external axis 3 in user-defined units
        Returns:
            tuple of the velocities of e1, e2 and e3 if in velocity mode, otherwise 0. Values are in user-defined units.
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.TargetVelocityRequest()
        request.app_name = self.GetAppName()
        request.velocity_e1 = e1
        request.velocity_e2 = e2
        request.velocity_e3 = e3

        e1 = 0
        e2 = 0
        e3 = 0

        response = self.__grpcStub.SetTargetVelocity(request)
        if response.HasField("velocity_e1"):
            e1 = response.velocity_e1
        if response.HasField("velocity_e2"):
            e2 = response.velocity_e2
        if response.HasField("velocity_e3"):
            e3 = response.velocity_e3

        return (e1, e2, e3)

    def SetTargetVelocityE1(self, vel: float) -> float:
        """
        Sets the target velocity of external axis 1 in velocity mode
        Parameters:
            vel: target velocity in user-defined units
        Returns:
            new target velocity or 0 if not in velocity mode
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.TargetVelocityRequest()
        request.app_name = self.GetAppName()
        request.velocity_e1 = vel

        response = self.__grpcStub.SetTargetVelocity(request)
        if response.HasField("velocity_e1"):
            return response.velocity_e1
        else:
            return 0

    def SetTargetVelocityE2(self, vel: float) -> float:
        """
        Sets the target velocity of external axis 2 in velocity mode
        Parameters:
            vel: target velocity in user-defined units
        Returns:
            new target velocity or 0 if not in velocity mode
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.TargetVelocityRequest()
        request.app_name = self.GetAppName()
        request.velocity_e2 = vel

        response = self.__grpcStub.SetTargetVelocity(request)
        if response.HasField("velocity_e2"):
            return response.velocity_e2
        else:
            return 0

    def SetTargetVelocityE3(self, vel: float) -> float:
        """
        Sets the target velocity of external axis 3 in velocity mode
        Parameters:
            vel: target velocity in user-defined units
        Returns:
            new target velocity or 0 if not in velocity mode
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.TargetVelocityRequest()
        request.app_name = self.GetAppName()
        request.velocity_e3 = vel

        response = self.__grpcStub.SetTargetVelocity(request)
        if response.HasField("velocity_e3"):
            return response.velocity_e3
        else:
            return 0

    def IsAutomaticMotion(self) -> bool:
        """
        Returns true if the robot moves automatically. This does not indicate other motion types, like jog motion!
        Returns:
            true if a Move To command is being executed, if a motion program is running or if the position interface is used.
        """
        motionState = self.GetMotionState()
        return (
            motionState.motionProgram.runState == robotcontrolapp_pb2.RunState.RUNNING
            or motionState.moveTo.runState == robotcontrolapp_pb2.RunState.RUNNING
            or (
                motionState.positionInterface.isEnabled
                and motionState.positionInterface.isInUse
            )
        )

    def WaitMotionDone(self, timeout: float) -> bool:
        """
        Waits until the Move-To command or motion program is done. See the criteria given for IsAutomaticMotion.
        Parameters:
            timeout: The function returns when the motion is done or when this timeout in s is exceeded
        Returns:
            true if motion is done, false on timeout
        """
        startTime = time.time()
        while True:
            if not self.IsAutomaticMotion():
                return True
            now = time.time()
            if now - startTime > timeout:
                break
            time.sleep(0.02)
        return False

    def GetSystemInfo(self) -> SystemInfo:
        """Gets the system information"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.SystemInfoRequest()
        request.app_name = self.GetAppName()
        return SystemInfoFromGrpc(self.__grpcStub.GetSystemInfo(request))

    def GetLicenseInfo(self) -> LicenseInfo:
        """Gets the license information"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.LicenseInfoRequest()
        request.app_name = self.GetAppName()
        return LicenseInfoFromGrpc(self.__grpcStub.GetLicensedFeatures(request))

    def IsFeatureLicensed(self, id: str) -> bool:
        """
        Checks whether the given feature is licensed via the robot control and is not expired.
        Parameters:
            id: feature ID
        Returns:
            true if the feature is licensed, false if not licensed or expired
        """
        info = self.GetLicenseInfo()
        if info.features.__contains__(id):
            return info.features[id].isLicensed
        return False

    def GetVelocityOverride(self) -> float:
        """
        Gets the current velocity override
        Returns:
            velocity multiplier in percent 0.0..100.0
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.RobotStateRequest()
        request.app_name = self.GetAppName()
        response = self.__grpcStub.GetRobotState(request)
        return response.velocity_override

    def SetVelocityOverride(self, velocityPercent: float) -> float:
        """
        Sets the velocity override
        Parameters:
            velocityPercent: requested velocity multiplier in percent 0.0..100.0
        Returns:
            actual velocity multiplier in percent 0.0..100.0
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.SetVelocityOverrideRequest()
        request.app_name = self.GetAppName()
        request.velocity_override = velocityPercent
        result = self.__grpcStub.SetVelocityOverride(request)
        return result.velocity_override

    # =========================================================================
    # Kinematics
    # =========================================================================
    def TranslateCartToJoint(
        self,
        x: float,
        y: float,
        z: float,
        a: float,
        b: float,
        c: float,
        initialJoints: list[float],
    ) -> tuple[list[float], robotcontrolapp_pb2.KinematicState]:
        """
        Translates a cartesian position to joint positions
        Parameters:
            x: X coordinate of the TCP in mm
            y: Y coordinate of the TCP in mm
            z: Z coordinate of the TCP in mm
            a: A orientation of the TCP in degrees
            b: B orientation of the TCP in degrees
            c: C orientation of the TCP in degrees
            initialJoints: 6 robot joints and 3 external joints. These are used to derive the initial joint configuration,
            e.g. whether the elbow points left or right. Set them to 0 if not relevant.
        Returns:
            tuple consisting of a list of joints (6 robot joints, 3 external joints) and the kinematic state. This is 0 if
            the conversion was successful or a different value on error.
        """
        return self.TranslateCartToJointFrame(x, y, z, a, b, c, initialJoints, "#base")

    def TranslateCartToJointFrame(
        self,
        x: float,
        y: float,
        z: float,
        a: float,
        b: float,
        c: float,
        initialJoints: list[float],
        referenceFrame: str,
    ) -> tuple[list[float], robotcontrolapp_pb2.KinematicState]:
        """
        Translates a cartesian position to joint positions
        Parameters:
            x: X coordinate of the TCP in mm
            y: Y coordinate of the TCP in mm
            z: Z coordinate of the TCP in mm
            a: A orientation of the TCP in degrees
            b: B orientation of the TCP in degrees
            c: C orientation of the TCP in degrees
            initialJoints: 6 robot joints and 3 external joints. These are used to derive the initial joint configuration,
            e.g. whether the elbow points left or right. Set them to 0 if not relevant.
            referenceFrame: referenceFrame reference frame to convert from. Set None or empty string for default value.
        Returns:
            tuple consisting of a list of joints (6 robot joints, 3 external joints) and the kinematic state. This is 0 if
            the conversion was successful or a different value on error.
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.CartToJointRequest()
        request.app_name = self.GetAppName()
        request.joints.extend(initialJoints)
        request.position.x = x
        request.position.y = y
        request.position.z = z
        request.orientation.x = a
        request.orientation.y = b
        request.orientation.z = c
        if referenceFrame is str and len(referenceFrame) > 0:
            request.reference_frame = referenceFrame

        response = self.__grpcStub.TranslateCartToJoint(request)
        return (response.joints, response.kinematicState)

    def TranslateJointToCartXYZ(
        self, joints: list[float]
    ) -> tuple[
        float, float, float, float, float, float, robotcontrolapp_pb2.KinematicState
    ]:
        """
        Translates joint positions to a cartesian position in base frame
        Parameters:
            joints: joint positions to translate
        Returns:
            A tuple containing the following values in order:
            result X coordinate of the TCP in mm,
            result Y coordinate of the TCP in mm,
            result Z coordinate of the TCP in mm,
            result A orientation of the TCP in degrees,
            result B orientation of the TCP in degrees,
            result C orientation of the TCP in degrees,
            the result state is written here. 0 on success, other value on error
        """
        return self.TranslateJointToCartXYZFrame(joints, "#base")

    def TranslateJointToCartXYZFrame(
        self, joints: list[float], referenceFrame: str
    ) -> tuple[
        float, float, float, float, float, float, robotcontrolapp_pb2.KinematicState
    ]:
        """
        Translates joint positions to a cartesian position
        Parameters:
            joints: joint positions to translate
            referenceFrame: referenceFrame reference frame to convert to. Set None or empty string for default value.
        Returns:
            A tuple containing the following values in order:
            result X coordinate of the TCP in mm,
            result Y coordinate of the TCP in mm,
            result Z coordinate of the TCP in mm,
            result A orientation of the TCP in degrees,
            result B orientation of the TCP in degrees,
            result C orientation of the TCP in degrees,
            the result state is written here. 0 on success, other value on error
        """
        (mat, state) = self.TranslateJointToCartFrame(joints, referenceFrame)
        (a, b, c) = mat.GetOrientation()
        return (mat.GetX(), mat.GetY(), mat.GetZ(), a, b, c, state)

    def TranslateJointToCart(
        self, joints: list[float]
    ) -> tuple[Matrix44, robotcontrolapp_pb2.KinematicState]:
        """
        Translates joint positions to a cartesian position. Note that out-of-range joint values may give you a
        Parameters:
            joints: joint positions to translate
            referenceFrame: referenceFrame reference frame to convert to. Set None or empty string for default value.
        Returns:
            the matrix defining position and orientation of the TCP is written here,
            the result state is written here. 0 on success, other value on error
        """
        return self.TranslateJointToCartFrame(joints, "#base")

    def TranslateJointToCartFrame(
        self, joints: list[float], referenceFrame: str
    ) -> tuple[Matrix44, robotcontrolapp_pb2.KinematicState]:
        """
        Translates joint positions to a cartesian position. Note that out-of-range joint values may give you a
        successful result that may not be reachable or could cause collisions.
        Parameters:
            joints: joint positions to translate
            referenceFrame: referenceFrame reference frame to convert to. Set None or empty string for default value.
        Returns:
            the matrix defining position and orientation of the TCP is written here,
            the result state is written here. 0 on success, other value on error

        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.JointToCartRequest()
        request.app_name = self.GetAppName()
        request.joints.extend(joints)
        if referenceFrame is str and len(referenceFrame) > 0:
            request.reference_frame = referenceFrame

        response = self.__grpcStub.TranslateJointToCart(request)
        return (Matrix44FromGrpc(response.position), response.kinematicState)

    # =========================================================================
    # File access
    # =========================================================================
    class FileReadIterator:
        """Iterator for reading a file into UploadFileRequests"""

        def __init__(
            self,
            appName: str,
            sourceFile: BufferedReader,
            targetFile: str,
            chunkSize: int,
        ):
            self.__file = sourceFile
            self.__chunkSize = chunkSize
            self.__request = robotcontrolapp_pb2.UploadFileRequest()
            self.__request.app_name = appName
            self.__request.binary_mode = True
            self.__request.filename = targetFile
            # Make sure at least one request is sent, even if empty. Otherwise we can not transmit empty files
            self.__anyRequestSent = False

        def __iter__(self):
            return self

        def __next__(self):
            data = self.__file.read(self.__chunkSize)
            # dataStr = data.decode("utf-8")
            if len(data) > 0:
                self.__anyRequestSent = True
                self.__request.data = data
                return self.__request

            if not self.__anyRequestSent:
                self.__anyRequestSent = True
                self.__request.data = bytes()
                return self.__request

            raise StopIteration

    class MemoryReadIterator:
        """Iterator for reading data from memory into UploadFileRequests"""

        def __init__(self, appName: str, data: bytes, targetFile: str, chunkSize: int):
            self.__data = memoryview(data)
            self.__chunkSize = chunkSize
            self.__dataIndex = 0
            self.__request = robotcontrolapp_pb2.UploadFileRequest()
            self.__request.app_name = appName
            self.__request.binary_mode = True
            self.__request.filename = targetFile
            # Make sure at least one request is sent, even if empty. Otherwise we can not transmit empty files
            self.__anyRequestSent = False

        def __iter__(self):
            return self

        def __next__(self):
            start = self.__dataIndex
            end = min(start + self.__chunkSize, len(self.__data))
            self.__dataIndex = end
            if start < end:
                self.__anyRequestSent = True
                # why can I not pass memoryview here?
                # self.__request.data = self.__data[start:end]
                self.__request.data = bytes(self.__data[start:end])
                return self.__request

            if not self.__anyRequestSent:
                self.__anyRequestSent = True
                self.__request.data = bytes()
                return self.__request

            raise StopIteration

    def UploadFileFromFile(self, sourceFile: str, targetFile: str) -> tuple[bool, str]:
        """
        Uploads a file to the robot control from a file

        Parameters:
            sourceFile: local source file with path relative to the app's directory
            targetFile: target file on the robot control, relative to the Data directory
        Returns:
            Tuple consisting of a boolean (true on success) and error string
        """
        if not self.IsConnected():
            raise NotConnectedException()

        with open(sourceFile, "rb") as file:
            try:
                CHUNK_SIZE = 8 * 1024
                iterator = AppClient.FileReadIterator(
                    self.GetAppName(), file, targetFile, CHUNK_SIZE
                )
                result = self.__grpcStub.UploadFile(iterator)
                return (result.success, result.error)
            except FileNotFoundError:
                raise
            except Exception as ex:
                return (False, str(ex))

    def UploadFileFromMemory(self, data: bytes, targetFile: str) -> tuple[bool, str]:
        """
        Uploads a file to the robot control from memory

        Parameters:
            data: file content
            targetFile: target file on the robot control, relative to the Data directory
        Returns:
            Tuple consisting of a boolean (true on success) and error string
        """
        if not self.IsConnected():
            raise NotConnectedException()

        try:
            CHUNK_SIZE = 8 * 1024
            iterator = AppClient.MemoryReadIterator(
                self.GetAppName(), data, targetFile, CHUNK_SIZE
            )
            result = self.__grpcStub.UploadFile(iterator)
            return (result.success, result.error)
        except Exception as ex:
            return (False, repr(ex))

    def DownloadFileToFile(self, sourceFile: str, targetFile: str) -> tuple[bool, str]:
        """
        Downloads a file from the robot control to a file

        Parameters:
            sourceFile: source file on the robot control, relative to the Data directory
            targetFile: local target, relative to the apps's directory
        Returns:
            Tuple consisting of a boolean (true on success) and error string
        """
        if not self.IsConnected():
            raise NotConnectedException()

        with open(targetFile, "wb") as file:
            request = robotcontrolapp_pb2.DownloadFileRequest()
            request.app_name = self.GetAppName()
            request.filename = sourceFile
            try:
                for chunk in self.__grpcStub.DownloadFile(request):
                    if chunk.success:
                        file.write(chunk.data)
                    else:
                        file.close()
                        return (False, chunk.error)
            except Exception as ex:
                return (False, repr(ex))
        return (True, "")

    def DownloadFileToMemory(self, sourceFile: str) -> tuple[bool, str, bytearray]:
        """
        Downloads a file from the robot control to memory

        Parameters:
            sourceFile: source file on the robot control, relative to the Data directory
        Returns:
            Tuple consisting of a boolean (true on success), error string and result data
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.DownloadFileRequest()
        request.app_name = self.GetAppName()
        request.filename = sourceFile
        resultData = bytearray()
        try:
            for chunk in self.__grpcStub.DownloadFile(request):
                if chunk.success:
                    resultData.extend(chunk.data)
                else:
                    return (False, chunk.error, resultData)
            return (True, "", resultData)
        except Exception as ex:
            return (False, repr(ex), bytearray())

    def RemoveFile(self, file: str) -> tuple[bool, str]:
        """
        Removes a file from the robot control
        Parameters:
            file: file on the robot control, relative to the Data directory
        Returns:
            true on success
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.RemoveFilesRequest()
        request.app_name = self.GetAppName()
        request.files.append(file)
        response = self.__grpcStub.RemoveFiles(request)

        if len(response.results) > 0 and not response.results[0].success:
            return (False, response.results[0].error)

        if response.success:
            return (True, "")

        return (False, "unknown error")

    def ListFiles(self, directory: str) -> DirectoryContent:
        """Gets the content of a directory"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ListFilesRequest()
        request.app_name = self.GetAppName()
        request.path = directory
        return DirectoryContentFromGrcp(self.__grpcStub.ListFiles(request))

    # =========================================================================
    # Program definition
    # =========================================================================

    def ClearMotionProgram(self):
        """Unloads the motion program"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.AddCommandRequest()
        request.app_name = self.GetAppName()
        request.clear_program = True
        result = self.__grpcStub.AddCommand(request)
        return result.success

    def AddMotionCommand(self, command: ICommand):
        """Appends a command to the main motion program (in memory only, no files are changed)"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.AddCommandRequest()
        request.app_name = self.GetAppName()
        request.clear_program = False
        request.commands.append(command.GetCmdParameters())
        result = self.__grpcStub.AddCommand(request)
        return result.success

    def SetMotionProgram(self, commands: list):
        """
        Unloads the motion program and loads the given commands
        Parameters:
            commands: List of commands (objects of base type ICommand)
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.AddCommandRequest()
        request.app_name = self.GetAppName()
        request.clear_program = True
        for c in commands:
            request.commands.append(c.GetCmdParameters())

        result = self.__grpcStub.AddCommand(request)
        return result.success

    # =========================================================================
    # Statistics
    # =========================================================================

    def GetStatistics(self, resetPartsCounters: bool) -> Statistics:
        """
        Gets the statistics data
        Parameters:
            resetPartsCounter: Set true to reset the parts counters (number variables #parts-good and #parts-bad) to 0
        Returns:
            Statistics data
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.StatisticsRequest()
        request.app_name = self.GetAppName()
        request.reset_parts_counter = resetPartsCounters
        return StatisticsFromGrpc(self.__grpcStub.GetStatistics(request))

    # =========================================================================
    # Reference frames
    # =========================================================================

    def ListUserFrames(self) -> list:
        """
        Gets all user frames
        Returns:
            List of user frames (objects of type UserFrame)
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ListUserFramesRequest()
        request.app_name = self.GetAppName()
        result = self.__grpcStub.ListUserFrames(request)

        ret = list()
        for f in result.frames:
            ret.append(UserFrameFromGrpc(f))
        return ret

    def GetUserFrame(self, frameName: str) -> UserFrame:
        """
        Gets a user frame by name
        Parameters:
            frameName: user frame name
        Returns:
            Requested user frame or empty user frame object (empty name)
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.GetUserFrameRequest()
        request.app_name = self.GetAppName()
        request.name = frameName
        result = self.__grpcStub.GetUserFrame(request)
        if result.HasField("frame"):
            return UserFrameFromGrpc(result.frame)
        else:
            return UserFrame()

    def SetUserFrame(self, frame: UserFrame):
        """
        Adds or changes a user frame. Throws exception on error.
        Parameters:
            frame: User frame to set
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.SetUserFrameRequest()
        request.app_name = self.GetAppName()
        request.frame.CopyFrom(frame.ToGrpc())

        result = self.__grpcStub.SetUserFrame(request)
        if not result.success:
            raise Exception(result.message)

    def RemoveUserFrame(self, frameName: str) -> bool:
        """
        Removes a user frame
        Parameters:
            frameName: user frame name
        Returns:
            True if a frame was removed
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.RemoveUserFrameRequest()
        request.app_name = self.GetAppName()
        request.name = frameName
        result = self.__grpcStub.RemoveUserFrame(request)
        return result.success

    # =========================================================================
    # Robot tool / gripper
    # =========================================================================

    def GetTool(self) -> str:
        """
        Gets the tool configuration file name
        Returns:
            Active tool configuration file name or empty string if no tool is configured
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.SetToolRequest()
        request.app_name = self.GetAppName()
        result = self.__grpcStub.SetTool(request)
        return result.active_tool

    def SetTool(self, toolName: str) -> str:
        """
        Loads a tool configuration from file
        Parametrs:
            toolName: Tool configuration file name or empty string to remove the tool
        Returns:
            Active tool configuration file name or empty string if no tool is configured
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.SetToolRequest()
        request.app_name = self.GetAppName()
        request.tool = toolName
        result = self.__grpcStub.SetTool(request)
        return result.active_tool

    def RemoveTool(self) -> str:
        """
        Removes the configured tool
        Returns:
            Active tool configuration file name or empty string if no tool is configured
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.SetToolRequest()
        request.app_name = self.GetAppName()
        request.tool = ""
        result = self.__grpcStub.SetTool(request)
        return result.active_tool

    # =========================================================================
    # App UI
    # =========================================================================
    def SendQueuedUIUpdates(self):
        """Send queued UI updates. Queueing benefits performance by sending all updates in a single message."""
        with self.__queuedUIUpdatesMutex:
            if len(self.__queuedUIUpdates.ui_changes) > 0:
                self.SendAction(self.__queuedUIUpdates)
                self.__queuedUIUpdates = robotcontrolapp_pb2.AppAction()

    def RequestUIElementState(self, elementName: str):
        """
        Requests the state of a UI element. The robot control will respond with a call of UiUpdateHandler()
        if the element exists and if it was changed after
        """
        request = robotcontrolapp_pb2.AppAction()
        request.request_ui_state.append(elementName)
        self.SendAction(request)

    def RequestUIElementStates(self, elementNames: set[str]):
        """
        Requests the state of several UI elements. The robot control will respond with a call of UiUpdateHandler()
        if the element exists and if it was changed
        """
        request = robotcontrolapp_pb2.AppAction()
        request.request_ui_state.extend(elementNames)
        self.SendAction(request)

    def SetUIVisibility(self, elementName: str, visible: bool):
        """Sets a UI element visible or hidden"""
        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        uiElement.is_visible = visible
        self.SendAction(request)

    def QueueSetUIVisibility(self, elementName: str, visible: bool):
        """Queues setting a UI element visible or hidden"""
        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            uiElement.is_visible = visible

    def SetUIVisibilitySet(self, elements: set[tuple[str, bool]]):
        """Set a list of UI element visible or hidden"""
        request = robotcontrolapp_pb2.AppAction()
        for element in elements:
            uiElement = request.ui_changes.add()
            uiElement.element_name = element[0]
            uiElement.is_visible = element[1]
        self.SendAction(request)

    def QueueSetUIVisibilitySet(self, elements: set[tuple[str, bool]]):
        """Queues setting a list of UI element visible or hidden"""
        with self.__queuedUIUpdatesMutex:
            for element in elements:
                uiElement = self.__queuedUIUpdates.ui_changes.add()
                uiElement.element_name = element[0]
                uiElement.is_visible = element[1]

    def SetCheckboxState(self, elementName: str, isChecked: bool):
        """Sets the checked state of a checkbox"""
        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        if isChecked:
            uiElement.state.checkbox_state = robotcontrolapp_pb2.CHECKED
        else:
            uiElement.state.checkbox_state = robotcontrolapp_pb2.UNCHECKED
        self.SendAction(request)

    def QueueSetCheckboxState(self, elementName: str, isChecked: bool):
        """Queues setting the checked state of a checkbox"""
        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            if isChecked:
                uiElement.state.checkbox_state = robotcontrolapp_pb2.CHECKED
            else:
                uiElement.state.checkbox_state = robotcontrolapp_pb2.UNCHECKED

    def SetDropDownState(self, elementName: str, selectedValue: str):
        """Sets the selected value of a drop down box"""
        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        uiElement.state.dropdown_state.selected_option = selectedValue
        self.SendAction(request)

    def QueueSetDropDownState(self, elementName: str, selectedValue: str):
        """Queues setting the selected value of a drop down box"""
        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            uiElement.element_name = elementName
        uiElement.state.dropdown_state.selected_option = selectedValue

    def SetDropDownStateList(
        self, elementName: str, selectedValue: str, selectableEntries: List[str]
    ):
        """Sets the selected value and the list of selectable values of a drop down box"""
        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        uiElement.state.dropdown_state.selected_option = selectedValue
        uiElement.state.dropdown_state.options.extend(selectableEntries)
        self.SendAction(request)

    def QueueSetDropDownStateList(
        self, elementName: str, selectedValue: str, selectableEntries: List[str]
    ):
        """Queues setting the selected value and the list of selectable values of a drop down box"""
        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            uiElement.element_name = elementName
            uiElement.state.dropdown_state.selected_option = selectedValue
            uiElement.state.dropdown_state.options.extend(selectableEntries)

    def SetText(self, elementName: str, value: str):
        """Sets the text of a text box, label, etc."""
        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        uiElement.state.textfield_state.current_text = value
        self.SendAction(request)

    def QueueSetText(self, elementName: str, value: str):
        """Queues setting the text of a text box, label, etc."""
        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            uiElement.state.textfield_state.current_text = value

    def SetNumber(self, elementName: str, value: float):
        """Sets the number value of a number box, text box, label, etc."""
        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        uiElement.state.numberfield_state.current_number = value
        self.SendAction(request)

    def QueueSetNumber(self, elementName: str, value: float):
        """Queues setting the number value of a number box, text box, label, etc."""
        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            uiElement.state.numberfield_state.current_number = value

    def SetImage(
        self,
        elementName: str,
        uiWidth: int,
        uiHeight: int,
        imageData: bytes,
        encoding: robotcontrolapp_pb2.ImageState.ImageData.ImageEncoding,
    ):
        """
        Sets the image of an image element in the UI
        Parameters:
            elementName: UI element name
            uiWidth: Width of the image in the UI in pixels - currently not used yet
            uiHeight: Height of the image in the UI in pixels - currently not used yet
            imageData: Image bytes. All shown images combined must be less than 290kB, otherwise the UI may fail to
                load after reconnect!
            encoding: Image encoding
        """
        # Check the image size. The CRI input buffer currently is 400kB and image data is transmitted base64 encoded.
        # This means an upper limit of less than 300kB.
        # Note that this limit effectively decreases when using more images or UI elements! The entire UI XML including all
        # images must fit, otherwise it will not be shown after reconnect.
        if len(imageData) > (290 * 1024):
            raise RuntimeError("Image too big! Images must be smaller than 290kB!")

        request = robotcontrolapp_pb2.AppAction()
        uiElement = request.ui_changes.add()
        uiElement.element_name = elementName
        uiElement.state.image_state.image_data.height = uiHeight
        uiElement.state.image_state.image_data.width = uiWidth
        uiElement.state.image_state.image_data.encoding = encoding
        uiElement.state.image_state.image_data.data = imageData
        self.SendAction(request)

    def SetImageFromFile(
        self, elementName: str, uiWidth: int, uiHeight: int, imageFile: str
    ):
        """
        Sets the image of an image element in the UI
        Parameters:
            elementName: UI element name
            uiWidth: Width of the image in the UI in pixels - currently not used yet
            uiHeight: Height of the image in the UI in pixels - currently not used yet
            imageFile: File name and path of the image file to load
        """
        with open(imageFile, "rb") as file:
            imageBytes = file.read()
            self.SetImage(
                elementName,
                uiWidth,
                uiHeight,
                imageBytes,
                robotcontrolapp_pb2.ImageState.ImageData.ImageEncoding.JPEG,
            )

    def QueueSetImage(
        self,
        elementName: str,
        uiWidth: int,
        uiHeight: int,
        imageData: bytearray,
        encoding: robotcontrolapp_pb2.ImageState.ImageData.ImageEncoding,
    ):
        """Queues setting the image of an image element in the UI"""

        # Check the image size. The CRI input buffer currently is 400kB and image data is transmitted base64 encoded.
        # This means an upper limit of less than 300kB.
        if len(imageData) > (290 * 1024):
            raise RuntimeError("Image too big! Images must be smaller than 290kB!")

        with self.__queuedUIUpdatesMutex:
            uiElement = self.__queuedUIUpdates.ui_changes.add()
            uiElement.element_name = elementName
            uiElement.state.image_state.image_data.height = uiHeight
            uiElement.state.image_state.image_data.width = uiWidth
            uiElement.state.image_state.image_data.encoding = encoding
            uiElement.state.image_state.image_data.data = imageData

    def _ShowDialog(
        self,
        message: str,
        title: str,
        dlgType: robotcontrolapp_pb2.ShowDialogRequest.DialogType,
    ):
        """
        Shows a dialog window to the user.
        Note: If iRC is not connected the dialog will never be shown. Currently there is no way for the app to find out
        whether this is the case. If iRC is older than V14-004 only error messages are shown.
        Parameters:
            message: The message to be displayed
            title: The dialog title
            dlgType: the dialog type (Info, Error, Warning)
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.ShowDialogRequest()
        request.app_name = self.GetAppName()
        request.message_dialog.type = dlgType
        request.message_dialog.title = title
        request.message_dialog.message = message
        self.__grpcStub.ShowDialog(request)

    def ShowInfoDialog(self, message: str, title: str):
        """
        Shows an info dialog window to the user.
        Note: If iRC is not connected or older than V14-004 the dialog will never be shown. Currently there is no way for
        the app to find out whether this is the case.
        Parameters:
            message: The message to be displayed
            title: The dialog title
        """
        self._ShowDialog(
            message, title, robotcontrolapp_pb2.ShowDialogRequest.DialogType.INFO
        )

    def ShowWarningDialog(self, message: str, title: str):
        """
        Shows an info dialog window to the user.
        Note: If iRC is not connected or older than V14-004 the dialog will never be shown. Currently there is no way for the
        app to find out whether this is the case.
        Parameters:
            message: The message to be displayed
            title: The dialog title
        """
        self._ShowDialog(
            message, title, robotcontrolapp_pb2.ShowDialogRequest.DialogType.WARNING
        )

    def ShowErrorDialog(self, message: str, title: str):
        """
        Shows an info dialog window to the user.
        Note: If iRC is not connected the dialog will never be shown. Currently there is no way for the app to find out
        whether this is the case.
        Parameters:
            message: The message to be displayed
            title: The dialog title
        """
        self._ShowDialog(
            message, title, robotcontrolapp_pb2.ShowDialogRequest.DialogType.ERROR
        )

    # =========================================================================
    # App web UI, displayed in the Robot Control GUI
    # =========================================================================

    def WebUIReload(self):
        """
        Reloads the web page on all connected RobotControl clients
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.WebUIReloadPageRequest()
        request.app_name = self.GetAppName()
        self.__grpcStub.WebUIReload(request)

    def WebUISetCurrentPage(self, url: str):
        """
        Sets the currently shown web page
        Parameters:
            url: URL to the web page. "$ROBOT_ADDRESS" is replaced by the IP address that the iRC GUI is connected to.
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.WebUIRequest()
        request.app_name = self.GetAppName()
        request.current_page = url
        self.__grpcStub.WebUIChange(request)

    def WebUISetAvailable(self, isAvailable: bool):
        """
        Sets the web view available or unavailable. Should be called once the web server is ready to serve pages.
        Parameters:
            isAvailable: Set true to show the web browser, false to show the unavailable message.
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.WebUIRequest()
        request.app_name = self.GetAppName()
        request.is_available = isAvailable
        self.__grpcStub.WebUIChange(request)

    def WebUISetUnavailableMessage(self, message: str):
        """
        Replaces the unavailable message
        Parameters:
            message: message to be shown to the user when the web view is set unavailable
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.WebUIRequest()
        request.app_name = self.GetAppName()
        request.unavailable_message = message
        self.__grpcStub.WebUIChange(request)

    def WebUISetShowNavigation(self, showNavigation: bool):
        """
        Shows or hides the navigation bar above the integrated web browser (buttons for history, home and show-in-web-browser)
        Parameters:
            showNavigation: true to show the navigation bar, false to hide it
        """
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.WebUIRequest()
        request.app_name = self.GetAppName()
        request.show_navigation = showNavigation
        self.__grpcStub.WebUIChange(request)

    # =========================================================================
    # Internal helpers
    # =========================================================================

    def CheckCoreVersion(self, sysInfo: SystemInfo):
        """Checks whether the connected robot supports all features of this AppClient"""
        if sysInfo.versionMajor > self.VERSION_MAJOR_MIN:
            return True

        if sysInfo.versionMajor == self.VERSION_MAJOR_MIN:
            if sysInfo.versionMinor > self.VERSION_MINOR_MIN:
                return True

            if sysInfo.versionMinor == self.VERSION_MINOR_MIN:
                if sysInfo.versionPatch >= self.VERSION_PATCH_MIN:
                    return True
        return False

    def SendCapabilities(self):
        """Sends the apps capabilities / API version to the server"""
        if not self.IsConnected():
            raise NotConnectedException()

        request = robotcontrolapp_pb2.CapabilitiesRequest()
        request.app_name = self.GetAppName()
        request.api_version_major = self.VERSION_MAJOR_MIN
        request.api_version_minor = self.VERSION_MINOR_MIN
        request.api_version_patch = self.VERSION_PATCH_MIN
        self.__grpcStub.SetCapabilities(request)

    # =========================================================================
    # Virtual methods to override
    # =========================================================================

    def _AppFunctionHandler(self, function: robotcontrolapp_pb2.AppFunction):
        """
        Gets called on remote app function calls received from the robot control.
        Override this in your app!
        """
        raise NotImplementedError()

    def _UiUpdateHandler(
        self,
        updates: protobufContainers.RepeatedCompositeFieldContainer[
            robotcontrolapp_pb2.AppUIElement
        ],
    ):
        """
        Gets called on remote UI update requests received from the robot control.
        Override this in your app!
        """
        raise NotImplementedError()

import unittest

from irc_app.RobotProgram.Command.ProgramControl import ProgramControl, Stop, Pause
from irc_app.rpc import robotcontrolapp_pb2


class CommandProgramControl(unittest.TestCase):
    def testConstructor(self):
        cmd = ProgramControl()
        self.assertTrue(cmd.GetCmdParameters().HasField("program_control"))
        self.assertEqual(
            robotcontrolapp_pb2.CmdProgramControlParameters.Pause,
            cmd.GetCmdParameters().program_control.type,
        )


class CommandPause(unittest.TestCase):
    def testConstructor(self):
        cmd = Pause()
        self.assertTrue(cmd.GetCmdParameters().HasField("program_control"))
        self.assertEqual(
            robotcontrolapp_pb2.CmdProgramControlParameters.Pause,
            cmd.GetCmdParameters().program_control.type,
        )


class CommandStop(unittest.TestCase):
    def testConstructor(self):
        cmd = Stop()
        self.assertTrue(cmd.GetCmdParameters().HasField("program_control"))
        self.assertEqual(
            robotcontrolapp_pb2.CmdProgramControlParameters.Stop,
            cmd.GetCmdParameters().program_control.type,
        )

import unittest

from irc_app.RobotProgram.Command.Gripper import Gripper
from irc_app.rpc import robotcontrolapp_pb2


class CommandGripperTest(unittest.TestCase):
    def testConstructor(self):
        cmd = Gripper()
        self.assertEqual(0, cmd.GetTargetState())
        self.assertTrue(cmd.GetCmdParameters().HasField("gripper"))
        self.assertEqual(1, len(cmd.GetCmdParameters().gripper.target_states))
        self.assertEqual(0, cmd.GetCmdParameters().gripper.target_states[0])

    def testSetTargetState(self):
        cmd = Gripper()

        cmd.SetTargetState(12)
        self.assertEqual(12, cmd.GetTargetState())
        self.assertEqual(1, len(cmd.GetCmdParameters().gripper.target_states))
        self.assertEqual(12, cmd.GetCmdParameters().gripper.target_states[0])

        cmd.SetTargetState(-1)
        self.assertEqual(-1, cmd.GetTargetState())
        self.assertEqual(1, len(cmd.GetCmdParameters().gripper.target_states))
        self.assertEqual(-1, cmd.GetCmdParameters().gripper.target_states[0])

        cmd.SetTargetState(100)
        self.assertEqual(100, cmd.GetTargetState())
        self.assertEqual(1, len(cmd.GetCmdParameters().gripper.target_states))
        self.assertEqual(100, cmd.GetCmdParameters().gripper.target_states[0])

        cmd.SetTargetState(101)
        self.assertEqual(101, cmd.GetTargetState())
        self.assertEqual(1, len(cmd.GetCmdParameters().gripper.target_states))
        self.assertEqual(101, cmd.GetCmdParameters().gripper.target_states[0])

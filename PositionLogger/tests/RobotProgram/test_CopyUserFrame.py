import unittest

from irc_app.RobotProgram.Command.CopyUserFrame import CopyUserFrame
from irc_app.rpc import robotcontrolapp_pb2


class CommandCopyUserFrameTest(unittest.TestCase):
    def testConstructor(self):
        cmd = CopyUserFrame()
        self.assertEqual("", cmd.GetFrom())
        self.assertEqual("", cmd.GetTo())
        self.assertTrue(cmd.GetCmdParameters().HasField("copy_user_frame"))
        self.assertEqual("", cmd.GetCmdParameters().copy_user_frame.from_frame)
        self.assertEqual("", cmd.GetCmdParameters().copy_user_frame.to_frame)

    def testSetFromTo(self):
        cmd = CopyUserFrame()

        frame_from = "Foo"
        frame_from_new = "Baz"
        frame_to = "Bar"
        frame_to_new = "Blub"

        cmd.SetFrom(frame_from)
        cmd.SetTo(frame_to)
        self.assertEqual(frame_from, cmd.GetFrom())
        self.assertEqual(frame_to, cmd.GetTo())
        self.assertTrue(cmd.GetCmdParameters().HasField("copy_user_frame"))
        self.assertEqual(frame_from, cmd.GetCmdParameters().copy_user_frame.from_frame)
        self.assertEqual(frame_to, cmd.GetCmdParameters().copy_user_frame.to_frame)

        cmd.SetFrom(frame_from_new)
        self.assertEqual(frame_from_new, cmd.GetFrom())
        self.assertEqual(frame_to, cmd.GetTo())
        self.assertTrue(cmd.GetCmdParameters().HasField("copy_user_frame"))
        self.assertEqual(
            frame_from_new, cmd.GetCmdParameters().copy_user_frame.from_frame
        )
        self.assertEqual(frame_to, cmd.GetCmdParameters().copy_user_frame.to_frame)

        cmd.SetTo(frame_to_new)
        self.assertEqual(frame_from_new, cmd.GetFrom())
        self.assertEqual(frame_to_new, cmd.GetTo())
        self.assertTrue(cmd.GetCmdParameters().HasField("copy_user_frame"))
        self.assertEqual(
            frame_from_new, cmd.GetCmdParameters().copy_user_frame.from_frame
        )
        self.assertEqual(frame_to_new, cmd.GetCmdParameters().copy_user_frame.to_frame)

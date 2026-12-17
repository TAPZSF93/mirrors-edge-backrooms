using System;
using System.IO;
using System.Text;
using System.Linq;
namespace Vacancy {
class Validate {
 static void Assert(bool result,string msg){
    if(!result)throw new Exception(msg);Console.WriteLine("PASS "+msg);
 }
 static int Main(string[] args){
    string root=Path.Combine(Path.GetFullPath(args[0]),Guid.NewGuid().ToString("N"));
    Directory.CreateDirectory(Path.Combine(root,"Config"));
    string source=Path.GetFullPath(args[1]);
    Session s=new Session(Console.WriteLine,root);
    Random r=new Random(223359);
    Assert(Session.Signature(499295)==13&&Session.Signature(417017)==9,"installed and featured seed profiles");
    Assert(Session.Approach(231697)==0&&Session.Approach(417017)==4&&Session.Approach(83)==5,"entrance layouts");
    int[] check={42,6,5,13,55,27,3,39,246,1,0,88,11,34,54,2,33,52,17,9,19,12,131,45,14,8};
    Assert(check.Select((key,index)=>Session.Approach(key)==index).All(v=>v),"all 26 startup areas agree with the map generator");
    Assert(Session.FirstWing(233651)==2&&Session.FirstWing(417017)==0,"wide and tight first wings");
    Assert(Session.SwingOrder(233651)==0&&Session.SwingOrder(417017)==2,"different bar positions");
    Assert(Session.Room(66405)==11&&Session.Room(417017)==2&&Session.Room(231697)==1,"distinct rooms after the first office");
    Assert(Session.Sequence(66405)==2&&Session.Sequence(417017)==1,"pairs and wallruns in reverse order");
    for(int i=0;i<10000;i++){
        int a=r.Next(1000000),b=r.Next(1000000),c=Session.Fresh(r,a,b);
        if(!Session.Different(c,a)||!Session.Different(c,b)||c==Session.Original)throw new Exception("repeated landmark");
        if(Session.FirstWing(c)==Session.FirstWing(a)||Session.FirstWing(c)==Session.FirstWing(b)
            ||Session.Room(c)==Session.Room(a)||Session.Room(c)==Session.Room(b)
            ||Session.Sequence(c)==Session.Sequence(a)||Session.Sequence(c)==Session.Sequence(b)
            ||Session.SwingOrder(c)==Session.SwingOrder(a)||Session.SwingOrder(c)==Session.SwingOrder(b))
            throw new Exception("repeated first wing, room, transfer or bar positions");
    }
    Assert(true,"10,000 New seed comparisons");
    File.Copy(source,s.Engine);
    s.Arm();
    Assert(File.ReadAllText(s.Engine).Contains("LocalMap="+Session.URL)&&!File.ReadAllText(s.Engine).Contains("StartupMovies=StartupMovie"),"temporary launch flags");
    s.Restore(false);
    Assert(Session.Hash(s.Engine)==Session.Hash(source)&&File.Exists(s.Record),"early recovery");
    s.Restore(true);
    Assert(!File.Exists(s.Record)&&Session.Hash(s.Engine)==Session.Hash(source),"unchanged settings restored byte-for-byte");
    s.Arm();
    new Session(null,root).Recover();
    Assert(!File.Exists(s.Record)&&Session.Hash(s.Engine)==Session.Hash(source),"interrupted startup recovered");
    s.Arm();
    string edit=File.ReadAllText(s.Engine).Replace("ResX=1920","ResX=1680");
    File.WriteAllText(s.Engine,edit);
    s.Restore(true);
    Assert(File.ReadAllText(s.Engine)==File.ReadAllText(source).Replace("ResX=1920","ResX=1680"),"player change retained while restoring two launcher changes");
    var custom=File.ReadAllText(source).Replace("TdMainMenu","MyOtherMap");
    File.WriteAllText(s.Engine,custom);
    s.Arm();s.Restore(true);
    Assert(File.ReadAllText(s.Engine)==custom,"custom startup target retained");
    File.WriteAllText(s.Engine,"unrelated");
    try{s.Arm();}catch(InvalidDataException){}
    Assert(!File.Exists(s.Record)&&File.ReadAllText(s.Engine)=="unrelated","unfamiliar configuration refused");
    File.WriteAllText(s.Engine,custom);
    Directory.CreateDirectory(s.Maps);
    File.WriteAllText(s.Dest,"do not replace");
    try{s.Install(417017);}catch(IOException){}
    Assert(File.ReadAllText(s.Dest)=="do not replace"&&!File.Exists(s.Owner),"unmanaged file protected");
    File.Move(s.Dest,Path.Combine(root,"unrelated_test.txt"));
    s.Install(417017);
    Assert(s.Installed()==417017&&Session.Hash(s.Dest)==Session.ReferenceHash,"featured level staged");
    var t=File.GetLastWriteTimeUtc(s.Dest);s.Install(417017);
    Assert(t==File.GetLastWriteTimeUtc(s.Dest),"replay avoids extra write");
    if(args.Length>=3){
       int other=int.Parse(args[2]);
       if(args.Length>=4){
           File.Copy(Path.Combine(args[3],"BR_Vacancy_p.me1"),s.Dest,true);
           File.Copy(Path.Combine(args[3],"installed.txt"),s.Owner,true);
           Assert(s.Installed()==other&&File.ReadAllLines(s.Owner)[2]==Session.Hash(s.Dest),"previous custom seed recognized");
       }
       s.Install(other);
       var stage=Session.Hash(s.Dest);
       Assert(File.ReadAllLines(s.Owner)[0]=="Vacancy-14"&&File.ReadAllLines(s.Owner)[2]==stage,"version 14 migration verified");
       Assert(s.Installed()==other&&stage!=Session.ReferenceHash,"different seed built locally");
       Console.WriteLine(stage);
       s.Install(other);
       Assert(Session.Hash(s.Dest)==stage,"same seed retained");
       s.Install(417017);
       Assert(s.Installed()==417017&&Session.Hash(s.Dest)==Session.ReferenceHash,"featured level restored");
    }
    Console.WriteLine("All checks passed.");return 0;
 }
}
}
